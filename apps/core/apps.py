from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.core'

    def ready(self):
        from . import limpieza_imagenes, signals  # noqa: F401

        limpieza_imagenes.conectar()
