"""Achica las imágenes que se subieron antes de limitar el lado mayor. Las nuevas ya se achican solas.

1. python manage.py optimizar_imagenes --simular            (solo muestra lo que bajaría)
2. python manage.py optimizar_imagenes                      (las cambia y conserva las originales)
3. python manage.py optimizar_imagenes --borrar-originales  (una hora después)
"""
import io
from datetime import datetime, timedelta

import requests
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from PIL import Image

from apps.core import alojamiento
from apps.core.models import ArchivoAlojado
from apps.core.storage import (
    PRINCIPAL, SEGUNDOS_CACHE, TAMANOS, generar_tamanos, lado_maximo, nombre_remoto, olvidar_enlaces,
)

ANTERIOR = 'anterior-'


def kb(peso):
    return f'{round(peso / 1024)} KB'


class Command(BaseCommand):
    help = 'Achica las imágenes ya subidas al alojamiento para que el sitio cargue más rápido.'

    def add_arguments(self, parser):
        parser.add_argument('--simular', action='store_true', help='Solo muestra lo que haría.')
        parser.add_argument(
            '--borrar-originales', action='store_true',
            help='Borra las versiones grandes ya reemplazadas hace más de una hora.',
        )

    def handle(self, *args, **opciones):
        if not opciones['simular'] and not settings.ALOJAMIENTO_ACTIVO:
            raise CommandError('Falta ALOJAMIENTO_CLAVE en el .env.')
        if opciones['borrar_originales']:
            self.borrar_originales(opciones['simular'])
        else:
            self.optimizar(opciones['simular'])

    def optimizar(self, simular):
        cambiadas = bien = errores = antes = despues = 0
        for alojado in ArchivoAlojado.objects.order_by('nombre'):
            try:
                pesos = self.optimizar_una(alojado, simular)
            except Exception as exc:
                errores += 1
                self.stdout.write(self.style.ERROR(f'Error en {alojado.nombre}: {exc}'))
                continue
            if not pesos:
                bien += 1
                continue
            cambiadas += 1
            antes += pesos[0]
            despues += pesos[1]
            self.stdout.write(f'{alojado.nombre}: {kb(pesos[0])} -> {kb(pesos[1])}')
        self.stdout.write(self.style.SUCCESS(
            f'{"Por optimizar" if simular else "Optimizadas"}: {cambiadas} ({kb(antes)} -> {kb(despues)}) · '
            f'ya estaban bien: {bien} · errores: {errores}'
        ))
        if cambiadas and not simular:
            self.stdout.write('Las originales se conservan. Dentro de una hora: optimizar_imagenes --borrar-originales')

    def optimizar_una(self, alojado, simular):
        """Devuelve (peso anterior, peso nuevo), o None si la imagen ya estaba bien."""
        actual = alojado.variantes[PRINCIPAL]
        r = requests.get(actual['url'], timeout=60)
        r.raise_for_status()
        with Image.open(io.BytesIO(r.content)) as imagen:
            if max(imagen.size) <= lado_maximo(alojado.nombre):
                return None
        contenido = generar_tamanos(io.BytesIO(r.content), alojado.nombre)[PRINCIPAL]
        if len(contenido) >= len(r.content):
            return None
        if simular:
            return len(r.content), len(contenido)

        with Image.open(io.BytesIO(contenido)) as imagen:
            ancho, alto = imagen.size
        # Nombre distinto: con el mismo, el alojamiento pisaría la original.
        carpeta, archivo = nombre_remoto(alojado.nombre, f'{PRINCIPAL}-{ancho}x{alto}')
        datos = alojamiento.subir(contenido, archivo, carpeta)
        try:
            self.registrar(alojado, actual, datos, ancho)
        except Exception:
            alojamiento.eliminar(datos['id'])
            raise
        olvidar_enlaces(alojado.nombre)
        return len(r.content), len(contenido)

    @transaction.atomic
    def registrar(self, alojado, actual, datos, ancho):
        fila = ArchivoAlojado.objects.select_for_update().filter(pk=alojado.pk).first()
        if not fila or fila.variantes.get(PRINCIPAL) != actual:
            raise CommandError('la imagen se cambió o se borró mientras se optimizaba')
        ahora = timezone.now().isoformat()
        variantes = {}
        for tamano, guardada in fila.variantes.items():
            # Sobra también un tamaño intermedio que ya sea mayor que la nueva principal.
            if tamano == PRINCIPAL or TAMANOS.get(tamano, 0) >= ancho:
                variantes[f'{ANTERIOR}{guardada["id"]}'] = {**guardada, 'reemplazada': ahora}
            else:
                variantes[tamano] = guardada
        variantes[PRINCIPAL] = {'id': datos['id'], 'url': datos['url']}
        fila.variantes = variantes
        fila.save(update_fields=['variantes'])

    def borrar_originales(self, simular):
        # El sitio recuerda los enlaces ese tiempo: antes de que venza se verían fotos rotas.
        limite = timezone.now() - timedelta(seconds=SEGUNDOS_CACHE)
        borradas = recientes = errores = 0
        for alojado in ArchivoAlojado.objects.order_by('nombre'):
            for clave in [c for c in alojado.variantes if c.startswith(ANTERIOR)]:
                datos = alojado.variantes[clave]
                if datetime.fromisoformat(datos['reemplazada']) > limite:
                    recientes += 1
                    continue
                if not simular:
                    try:
                        alojamiento.eliminar(datos['id'])
                    except alojamiento.AlojamientoError as exc:
                        errores += 1
                        self.stdout.write(self.style.ERROR(f'Error en {alojado.nombre}: {exc}'))
                        continue
                    self.quitar(alojado.pk, clave)
                borradas += 1
        self.stdout.write(self.style.SUCCESS(
            f'Originales {"por borrar" if simular else "borradas"}: {borradas} · errores: {errores}'
        ))
        if recientes:
            self.stdout.write(f'{recientes} se reemplazaron hace menos de una hora: repite el comando más tarde.')

    @transaction.atomic
    def quitar(self, pk, clave):
        fila = ArchivoAlojado.objects.select_for_update().filter(pk=pk).first()
        if fila and fila.variantes.pop(clave, None):
            fila.save(update_fields=['variantes'])
