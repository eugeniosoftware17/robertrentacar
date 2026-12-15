from django import template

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


@register.simple_tag(takes_context=True)
def url_absoluta(context, url):
    """Antepone el dominio del sitio solo si el enlace es relativo."""
    return context['request'].build_absolute_uri(url)
