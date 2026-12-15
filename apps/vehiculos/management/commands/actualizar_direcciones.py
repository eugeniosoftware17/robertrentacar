from django.core.management.base import BaseCommand

from apps.vehiculos.models import Vehiculo


class Command(BaseCommand):
    help = (
        'Actualiza la dirección web de los vehículos cuyo nombre ya se corrigió '
        '(p. ej. toyota-raris-2020). La dirección vieja queda redirigiendo a la nueva.'
    )

    def add_arguments(self, parser):
        parser.add_argument('--simular', action='store_true', help='Solo muestra lo que haría.')

    def handle(self, *args, **opciones):
        total = 0
        for vehiculo in Vehiculo.objects.all():
            if not vehiculo.slug_desactualizado():
                continue
            total += 1
            anterior = vehiculo.slug
            if opciones['simular']:
                nueva = vehiculo.generar_slug_unico()
            else:
                vehiculo.save()
                nueva = vehiculo.slug
            self.stdout.write(f'{anterior} -> {nueva}')
        self.stdout.write(f'{"Por actualizar" if opciones["simular"] else "Actualizadas"}: {total}')
