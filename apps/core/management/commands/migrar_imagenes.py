from django.apps import apps
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.core.management.base import BaseCommand, CommandError
from django.db import models

from apps.core.models import ArchivoAlojado
from apps.core.storage import alojar, va_al_alojamiento


class Command(BaseCommand):
    help = (
        'Sube al alojamiento las imágenes que están en media/. No borra los archivos '
        'locales y se puede repetir: omite las ya subidas.'
    )

    def add_arguments(self, parser):
        parser.add_argument('--simular', action='store_true', help='Solo muestra lo que haría.')

    def handle(self, *args, **opciones):
        simular = opciones['simular']
        if not simular and not settings.ALOJAMIENTO_ACTIVO:
            raise CommandError('Falta ALOJAMIENTO_CLAVE en el .env.')

        local = FileSystemStorage()
        ya_subidas = set(ArchivoAlojado.objects.values_list('nombre', flat=True))
        nombres = set()
        for modelo in apps.get_models():
            for campo in modelo._meta.local_fields:
                if isinstance(campo, models.FileField):
                    nombres.update(
                        n for n in modelo._base_manager.values_list(campo.name, flat=True)
                        if n and va_al_alojamiento(n)
                    )

        subidas = faltan = errores = 0
        for nombre in sorted(nombres - ya_subidas):
            if not local.exists(nombre):
                faltan += 1
                self.stdout.write(self.style.WARNING(f'No está en media/: {nombre}'))
                continue
            if simular:
                subidas += 1
                self.stdout.write(f'Se subiría: {nombre}')
                continue
            try:
                with local.open(nombre) as archivo:
                    variantes = alojar(nombre, archivo)
            except Exception as exc:
                errores += 1
                self.stdout.write(self.style.ERROR(f'Error en {nombre}: {exc}'))
            else:
                subidas += 1
                self.stdout.write(f'Subida: {nombre} ({", ".join(variantes)})')

        self.stdout.write(
            f'{"Por subir" if simular else "Subidas"}: {subidas} · '
            f'ya estaban: {len(nombres & ya_subidas)} · sin archivo: {faltan} · errores: {errores}'
        )
