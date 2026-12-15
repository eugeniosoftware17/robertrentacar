"""Cliente del alojamiento de archivos (Cloud Tech System). Solo se usa desde el servidor."""
import requests
from django.conf import settings


class AlojamientoError(Exception):
    pass


def _pedir(metodo, ruta, timeout, **kwargs):
    try:
        r = requests.request(
            metodo,
            settings.ALOJAMIENTO_URL + ruta,
            headers={'X-API-Key': settings.ALOJAMIENTO_CLAVE},
            timeout=timeout,
            **kwargs,
        )
    except requests.RequestException as exc:
        raise AlojamientoError(f'Sin respuesta del alojamiento: {exc}') from exc
    return r


def subir(contenido, nombre, carpeta=''):
    """Sube bytes y devuelve los datos del archivo ('id', 'url', 'peso'...).

    Si ya hay uno con el mismo nombre en esa carpeta, el alojamiento lo reemplaza.
    """
    r = _pedir(
        'POST', 'archivos/', 60,
        data={'proyecto': settings.ALOJAMIENTO_PROYECTO, 'carpeta': carpeta},
        files={'archivo': (nombre, contenido)},
    )
    try:
        datos = r.json()
    except ValueError:
        datos = {}
    if not r.ok or 'url' not in datos or 'id' not in datos:
        raise AlojamientoError(f'Error {r.status_code}: {datos.get("detail", r.text[:200])}')
    return datos


def eliminar(id_archivo):
    r = _pedir('DELETE', f'archivos/{id_archivo}/', 15)
    if not r.ok and r.status_code != 404:
        raise AlojamientoError(f'Error {r.status_code} al borrar el archivo {id_archivo}')
