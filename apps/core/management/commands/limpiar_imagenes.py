from datetime import timedelta

from django.conf import settings
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from apps.core.limpieza_imagenes import nombres_en_uso
from apps.core.models import ArchivoAlojado


class Command(BaseCommand):
    help = 'Borra del alojamiento las imágenes que ya no usa ningún registro (p. ej. si falló al eliminarlas).'

    def add_arguments(self, parser):
        parser.add_argument('--simular', action='store_true', help='Solo muestra lo que haría.')

    def handle(self, *args, **opciones):
        if not opciones['simular'] and not settings.ALOJAMIENTO_ACTIVO:
            raise CommandError('Falta ALOJAMIENTO_CLAVE en el .env.')
        # Margen de una hora: una subida en curso puede no estar asignada todavía.
        candidatos = ArchivoAlojado.objects.filter(creado_en__lt=timezone.now() - timedelta(hours=1))
        nombres = set(candidatos.values_list('nombre', flat=True)) - nombres_en_uso()
        for nombre in sorted(nombres):
            if opciones['simular']:
                self.stdout.write(f'Se borraría: {nombre}')
                continue
            default_storage.delete(nombre)
            fallo = ArchivoAlojado.objects.filter(nombre=nombre).exists()
            self.stdout.write(f'{"No se pudo borrar" if fallo else "Borrada"}: {nombre}')
        self.stdout.write(f'Imágenes sin uso: {len(nombres)}')
