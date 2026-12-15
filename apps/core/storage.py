"""Almacenamiento de archivos: imágenes públicas en el alojamiento, el resto en media/.

Al subir una imagen se guarda en varios tamaños WebP. Los enlaces del alojamiento
son aleatorios, por eso quedan registrados en ArchivoAlojado. Una imagen sin
registro se sirve desde media/ como siempre, así que se puede migrar poco a poco.
"""
import hashlib
import io
import logging
import os
import posixpath

import requests
from django.conf import settings
from django.core.cache import cache
from django.core.files.base import ContentFile
from django.core.files.storage import FileSystemStorage
from django.db import DatabaseError, transaction
from django.utils.crypto import get_random_string
from PIL import Image, ImageOps

from . import alojamiento

logger = logging.getLogger(__name__)

# Ancho máximo en px. De menor a mayor: la última es la que devuelve .url
TAMANOS = {'chica': 400, 'mediana': 800, 'grande': 1600}
PRINCIPAL = 'grande'
CALIDAD_WEBP = 82
# Lado mayor en px, para que las fotos verticales no queden enormes.
LADO_MAXIMO = 1600
LADOS_POR_CARPETA = {'sitio/logo/': 460, 'sitio/favicon/': 256}
# Cuánto recuerda cada proceso los enlaces de una imagen.
SEGUNDOS_CACHE = 3600

# Los enlaces del alojamiento son públicos: lo de reservas/ (videos y fotos de
# entrega y devolución) exige login y NO debe salir de media/.
CARPETAS_ALOJADAS = ('vehiculos/', 'sitio/')
CARPETAS_LOCALES = ('sitio/preview/',)


def va_al_alojamiento(nombre):
    return nombre.startswith(CARPETAS_ALOJADAS) and not nombre.startswith(CARPETAS_LOCALES)


def lado_maximo(nombre):
    return next((lado for carpeta, lado in LADOS_POR_CARPETA.items() if nombre.startswith(carpeta)), LADO_MAXIMO)


def generar_tamanos(archivo, nombre=''):
    """Devuelve {tamaño: bytes WebP}. No agranda imágenes: omite los tamaños que sobran."""
    archivo.seek(0)
    with Image.open(archivo) as original:
        imagen = ImageOps.exif_transpose(original)
        transparente = imagen.has_transparency_data
        imagen = imagen.convert('RGBA' if transparente else 'RGB')
    lado = lado_maximo(nombre)
    imagen.thumbnail((lado, lado), Image.Resampling.LANCZOS)
    salida = {}
    for tamano, ancho in TAMANOS.items():
        if tamano != PRINCIPAL and imagen.width <= ancho:
            continue
        copia = imagen
        if imagen.width > ancho:
            alto = max(1, round(imagen.height * ancho / imagen.width))
            copia = imagen.resize((ancho, alto), Image.Resampling.LANCZOS)
        buffer = io.BytesIO()
        copia.save(buffer, 'WEBP', quality=CALIDAD_WEBP)
        salida[tamano] = buffer.getvalue()
    return salida


def _clave_cache(nombre):
    return 'alojado:' + hashlib.md5(nombre.encode()).hexdigest()


def olvidar_enlaces(nombre):
    cache.delete(_clave_cache(nombre))


def nombre_remoto(nombre, tamano):
    """(carpeta, archivo) de un tamaño en el alojamiento."""
    carpeta, base = posixpath.split(nombre)
    # El hash evita que foto.png y foto.jpg se reemplacen entre sí.
    return carpeta, f'{os.path.splitext(base)[0]}-{hashlib.md5(nombre.encode()).hexdigest()[:6]}-{tamano}.webp'


def _borrar_remotos(variantes):
    """Devuelve True si se borraron todos los tamaños."""
    completo = True
    for datos in variantes.values():
        try:
            alojamiento.eliminar(datos['id'])
        except alojamiento.AlojamientoError:
            logger.exception('No se pudo borrar del alojamiento el archivo %s', datos['id'])
            completo = False
    return completo


def alojar(nombre, archivo):
    """Sube todos los tamaños de una imagen y registra sus enlaces. Todo o nada."""
    from .models import ArchivoAlojado

    tamanos = generar_tamanos(archivo, nombre)
    variantes = {}
    try:
        for tamano, contenido in tamanos.items():
            carpeta, remoto = nombre_remoto(nombre, tamano)
            datos = alojamiento.subir(contenido, remoto, carpeta)
            variantes[tamano] = {'id': datos['id'], 'url': datos['url']}
        with transaction.atomic():
            ArchivoAlojado.objects.update_or_create(nombre=nombre, defaults={'variantes': variantes})
    except Exception:
        _borrar_remotos(variantes)
        raise
    olvidar_enlaces(nombre)
    return variantes


class AlojamientoStorage(FileSystemStorage):
    def variantes(self, nombre):
        """Enlaces por tamaño, o {} si el archivo está en media/."""
        from .models import ArchivoAlojado

        nombre = str(nombre).replace('\\', '/')
        if not va_al_alojamiento(nombre):
            return {}
        clave = _clave_cache(nombre)
        guardado = cache.get(clave)
        if guardado is None:
            try:
                guardado = ArchivoAlojado.objects.filter(nombre=nombre).values_list(
                    'variantes', flat=True,
                ).first() or {}
            except DatabaseError:
                logger.exception('No se pudo leer ArchivoAlojado (¿falta correr migrate?)')
                return {}
            cache.set(clave, guardado, SEGUNDOS_CACHE if guardado else 60)
        return guardado

    def url(self, name, tamano=PRINCIPAL):
        variantes = self.variantes(name) if name else {}
        if variantes:
            return (variantes.get(tamano) or variantes[PRINCIPAL])['url']
        return super().url(name)

    def get_available_name(self, name, max_length=None):
        # Nombre siempre único: la base puede tener fotos que no están en este disco.
        name = str(name).replace('\\', '/')
        if va_al_alojamiento(name):
            raiz, ext = os.path.splitext(name)
            sufijo = f'-{get_random_string(8).lower()}{ext}'
            if max_length:
                raiz = raiz[:max_length - len(sufijo)]
            name = raiz + sufijo
        return super().get_available_name(name, max_length=max_length)

    def _save(self, name, content):
        nombre = str(name).replace('\\', '/')
        if settings.ALOJAMIENTO_ACTIVO and va_al_alojamiento(nombre):
            try:
                alojar(nombre, content)
                return nombre
            except Exception:
                # Formato no admitido (SVG) o alojamiento caído: no se pierde la
                # subida, queda en media/ y «migrar_imagenes» la puede reintentar.
                logger.exception('%s se guardó en media/ en vez del alojamiento', nombre)
                content.seek(0)
        return super()._save(name, content)

    def _open(self, name, mode='rb'):
        variantes = {} if super().exists(name) else self.variantes(name)
        if variantes:
            r = requests.get(variantes[PRINCIPAL]['url'], timeout=30)
            r.raise_for_status()
            return ContentFile(r.content, name=name)
        return super()._open(name, mode)

    def exists(self, name):
        return super().exists(name) or bool(self.variantes(name))

    def size(self, name):
        if not super().exists(name) and self.variantes(name):
            with self._open(name) as archivo:
                return archivo.size
        return super().size(name)

    def delete(self, name):
        from .models import ArchivoAlojado

        nombre = str(name).replace('\\', '/')
        if settings.ALOJAMIENTO_ACTIVO and va_al_alojamiento(nombre):
            alojado = ArchivoAlojado.objects.filter(nombre=nombre).first()
            # Si falla se conserva el registro para que «limpiar_imagenes» reintente.
            if alojado and _borrar_remotos(alojado.variantes):
                alojado.delete()
            olvidar_enlaces(nombre)
        super().delete(name)
