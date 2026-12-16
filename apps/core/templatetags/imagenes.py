from django import template
from django.utils.html import format_html

from apps.core.storage import TAMANOS

register = template.Library()


def url_imagen(imagen, tamano='grande'):
    """Enlace de una imagen en el tamaño pedido: 'chica', 'mediana' o 'grande'.

    Si no está en el alojamiento (media/ o un enlace externo) devuelve su url normal.
    """
    if not imagen:
        return ''
    variantes = getattr(getattr(imagen, 'storage', None), 'variantes', None)
    if variantes is not None:
        return imagen.storage.url(imagen.name, tamano)
    return imagen.url


register.filter('imagen', url_imagen)


@register.simple_tag
def srcset_tarjeta(imagen):
    """srcset y sizes de la foto de una tarjeta: el navegador baja la de 400 u 800 px según la pantalla.

    Vacío si la imagen no tiene versión chica (está en media/ o ya es pequeña).
    """
    chica, mediana = url_imagen(imagen, 'chica'), url_imagen(imagen, 'mediana')
    if chica == mediana:
        return ''
    # Anchos de .sitio-grid: una columna en el celular; después, columnas de 260 a 400 px.
    return format_html(
        ' srcset="{} {}w, {} {}w" sizes="(max-width: 590px) 92vw, (max-width: 1100px) 400px, 270px"',
        chica, TAMANOS['chica'], mediana, TAMANOS['mediana'],
    )


@register.simple_tag(takes_context=True)
def url_absoluta(context, url):
    """Antepone el dominio del sitio solo si el enlace es relativo."""
    return context['request'].build_absolute_uri(url)
