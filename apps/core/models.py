from django.db import models

from .permisos import MODULOS


class AccesoModulo(models.Model):
    modulo = models.CharField(
        'Módulo',
        max_length=30,
        choices=[(k, v) for k, v in MODULOS.items()],
        unique=True,
    )
    permitido = models.BooleanField('Permitido para empleados', default=True)

    class Meta:
        verbose_name = 'Acceso de empleado'
        verbose_name_plural = 'Accesos de empleados'
        ordering = ['modulo']
        permissions = [
            ('modulo_dashboard', 'Acceder al Dashboard'),
            ('modulo_calendario', 'Acceder al Calendario'),
            ('modulo_vehiculos', 'Acceder a Vehículos'),
            ('modulo_mantenimiento', 'Acceder a Mantenimiento'),
            ('modulo_reservas', 'Acceder a Reservas'),
            ('modulo_clientes', 'Acceder a Clientes'),
            ('modulo_pagos', 'Acceder a Pagos'),
            ('modulo_correos', 'Acceder a Correos'),
            ('modulo_reportes', 'Acceder a Reportes'),
            ('modulo_configuracion', 'Acceder a Configuración'),
            ('modulo_sitio_web', 'Acceder al Sitio web'),
            ('modulo_finanzas', 'Acceder a Nómina y gastos'),
        ]

    def __str__(self):
        estado = 'Sí' if self.permitido else 'No'
        return f'{self.get_modulo_display()} — {estado}'


class ArchivoAlojado(models.Model):
    """Enlaces de una imagen en el alojamiento externo, uno por tamaño."""

    nombre = models.CharField('Nombre interno', max_length=255, unique=True)
    variantes = models.JSONField('Enlaces por tamaño')
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Archivo alojado'
        verbose_name_plural = 'Archivos alojados'

    def __str__(self):
        return self.nombre
