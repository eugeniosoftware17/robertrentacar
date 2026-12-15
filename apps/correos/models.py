from django.conf import settings
from django.db import models

from .plantillas import PLANTILLAS


class CorreoEnviado(models.Model):
    class Estado(models.TextChoices):
        ENVIADO = 'enviado', 'Enviado'
        ERROR = 'error', 'No se envió'

    email = models.EmailField('Correo', db_index=True)
    nombre = models.CharField('Nombre', max_length=200, blank=True)
    cliente = models.ForeignKey(
        'clientes.Cliente', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='correos', verbose_name='Cliente',
    )
    plantilla = models.CharField('Tipo', max_length=20, choices=[(k, v['etiqueta']) for k, v in PLANTILLAS.items()])
    idioma = models.CharField('Idioma', max_length=2, default='es')
    asunto = models.CharField('Asunto', max_length=200)
    mensaje = models.TextField('Mensaje')
    estado = models.CharField('Estado', max_length=10, choices=Estado.choices)
    error = models.CharField('Error', max_length=300, blank=True)
    enviado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='+', verbose_name='Enviado por',
    )
    creado_en = models.DateTimeField('Fecha', auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-creado_en', '-pk']
        verbose_name = 'Correo enviado'
        verbose_name_plural = 'Correos enviados'

    def __str__(self):
        return f'{self.email} — {self.asunto}'


class CorreoBaja(models.Model):
    """Personas que pidieron no recibir más correos."""

    email = models.EmailField('Correo', unique=True)
    creado_en = models.DateTimeField('Fecha', auto_now_add=True)

    class Meta:
        verbose_name = 'Baja de correos'
        verbose_name_plural = 'Bajas de correos'

    def __str__(self):
        return self.email
