"""Borra del alojamiento (y de media/) las imágenes que se eliminan o reemplazan."""
import logging

from django.apps import apps
from django.core.files.storage import default_storage
from django.db import models, transaction
from django.db.models.signals import post_delete, post_save, pre_save

from .storage import va_al_alojamiento

logger = logging.getLogger(__name__)


def campos_alojados():
    """{modelo: [campos]} de los archivos que van al alojamiento."""
    resultado = {}
    for modelo in apps.get_models():
        campos = [
            c.name for c in modelo._meta.local_fields
            if isinstance(c, models.FileField)
            and isinstance(c.upload_to, str) and va_al_alojamiento(c.upload_to)
        ]
        if campos:
            resultado[modelo] = campos
    return resultado


def nombres_en_uso():
    nombres = set()
    for modelo, campos in campos_alojados().items():
        for campo in campos:
            nombres.update(n for n in modelo._base_manager.values_list(campo, flat=True) if n)
    return nombres


def _en_uso(nombre):
    return any(
        modelo._base_manager.filter(**{campo: nombre}).exists()
        for modelo, campos in campos_alojados().items() for campo in campos
    )


def _borrar_al_confirmar(nombres):
    nombres = {n for n in nombres if n and va_al_alojamiento(n)}
    if not nombres:
        return

    def borrar():
        for nombre in nombres:
            try:
                if not _en_uso(nombre):
                    default_storage.delete(nombre)
            except Exception:
                logger.exception('No se pudo borrar la imagen %s', nombre)

    # Si la operación se revierte, la imagen se conserva.
    transaction.on_commit(borrar)


def _recordar_anteriores(sender, instance, raw=False, **kwargs):
    instance._imagenes_anteriores = set()
    if instance.pk and not raw:
        fila = sender._base_manager.filter(pk=instance.pk).values_list(*campos_alojados()[sender]).first()
        instance._imagenes_anteriores = {n for n in fila or () if n}


def _tras_guardar(sender, instance, **kwargs):
    # _en_uso() descarta las que no cambiaron.
    actuales = {getattr(instance, c).name for c in campos_alojados()[sender] if getattr(instance, c)}
    _borrar_al_confirmar(instance.__dict__.pop('_imagenes_anteriores', set()) - actuales)


def _tras_eliminar(sender, instance, **kwargs):
    _borrar_al_confirmar({getattr(instance, c).name for c in campos_alojados()[sender] if getattr(instance, c)})


def conectar():
    for modelo in campos_alojados():
        uid = f'limpieza_imagenes_{modelo._meta.label}'
        pre_save.connect(_recordar_anteriores, sender=modelo, dispatch_uid=uid)
        post_save.connect(_tras_guardar, sender=modelo, dispatch_uid=uid)
        post_delete.connect(_tras_eliminar, sender=modelo, dispatch_uid=uid)
