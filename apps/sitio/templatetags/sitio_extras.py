from urllib.parse import quote

from django import template

from apps.sitio.i18n import IDIOMA_DEFECTO, SINONIMOS_CATEGORIA, texto, texto_categoria, texto_transmision

register = template.Library()


@register.simple_tag
def whatsapp_url(sitio, mensaje=None):
    return sitio.url_whatsapp(mensaje=mensaje)


@register.simple_tag(takes_context=True)
def t(context, clave, **kwargs):
    idioma = context.get('idioma_actual', IDIOMA_DEFECTO)
    return texto(clave, idioma, **kwargs)


@register.simple_tag(takes_context=True)
def t_ciudad(context, clave, **kwargs):
    """Como {% t %}, completando {ciudad} con la de la empresa."""
    idioma = context.get('idioma_actual', IDIOMA_DEFECTO)
    ciudad = getattr(context.get('empresa'), 'ciudad', '') or texto('seo_ciudad_defecto', idioma)
    return texto(clave, idioma, ciudad=ciudad, **kwargs)


@register.simple_tag(takes_context=True)
def t_categoria(context, valor):
    idioma = context.get('idioma_actual', IDIOMA_DEFECTO)
    return texto_categoria(valor, idioma) or str(valor or '')


@register.filter
def sinonimos_categoria(categoria):
    return SINONIMOS_CATEGORIA.get(getattr(categoria, 'slug', ''), '')


@register.simple_tag(takes_context=True)
def t_transmision(context, valor):
    idioma = context.get('idioma_actual', IDIOMA_DEFECTO)
    return texto_transmision(valor, idioma)


@register.simple_tag(takes_context=True)
def campo(context, obj, nombre):
    """Devuelve el campo `<nombre>_en` del objeto si el idioma es inglés y
    tiene contenido; si no, cae al campo en español `<nombre>`."""
    idioma = context.get('idioma_actual', IDIOMA_DEFECTO)
    valor_es = getattr(obj, nombre, '') or ''
    if idioma == 'en':
        valor_en = getattr(obj, f'{nombre}_en', '') or ''
        if valor_en:
            return valor_en
    return valor_es


@register.inclusion_tag('sitio/partials/compartir.html', takes_context=True)
def compartir_vehiculo(context, vehiculo):
    idioma = context.get('idioma_actual', IDIOMA_DEFECTO)
    url = context['request'].build_absolute_uri(vehiculo.get_absolute_url())
    mensaje = texto(
        'comp_texto', idioma,
        vehiculo=vehiculo.nombre_corto,
        empresa=context['empresa'].nombre,
        precio=f'{vehiculo.tarifa_diaria:.0f}',
    )
    u, m = quote(url, safe=''), quote(mensaje, safe='')
    return {
        'idioma_actual': idioma,
        'url': url,
        'titulo': vehiculo.nombre_corto,
        'texto': mensaje,
        'enlaces': {
            'whatsapp': f'https://wa.me/?text={m}%0A{u}',
            'facebook': f'https://www.facebook.com/sharer/sharer.php?u={u}',
            'x': f'https://twitter.com/intent/tweet?text={m}&url={u}',
            'telegram': f'https://t.me/share/url?url={u}&text={m}',
            'correo': f'mailto:?subject={quote(vehiculo.nombre_corto, safe="")}&body={m}%0A%0A{u}',
        },
    }
