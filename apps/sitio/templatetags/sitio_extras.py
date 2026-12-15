from urllib.parse import quote

from django import template

from apps.sitio.i18n import (
    IDIOMA_DEFECTO,
    SINONIMOS_CATEGORIA,
    TEXTOS,
    texto,
    texto_categoria,
    texto_color,
    texto_tipo,
    texto_transmision,
)
from apps.sitio.rasgos import uso_y_rasgos
from apps.sitio.seo import descripcion_vehiculo

register = template.Library()


@register.simple_tag(takes_context=True)
def whatsapp_url(context, sitio, mensaje=None):
    idioma = context.get('idioma_actual', IDIOMA_DEFECTO)
    if mensaje is None and idioma != IDIOMA_DEFECTO:
        mensaje = texto('wa_general', idioma)
    return sitio.url_whatsapp(mensaje=mensaje)


@register.simple_tag(takes_context=True)
def t(context, clave, **kwargs):
    idioma = context.get('idioma_actual', IDIOMA_DEFECTO)
    return texto(clave, idioma, **kwargs)


@register.simple_tag(takes_context=True)
def t_ciudad(context, clave, **kwargs):
    """Como {% t %}, completando {ciudad}, {empresa}, {precio} (el más bajo) y {h}."""
    idioma = context.get('idioma_actual', IDIOMA_DEFECTO)
    empresa = context.get('empresa')
    datos = {
        'ciudad': getattr(empresa, 'ciudad', '') or texto('seo_ciudad_defecto', idioma),
        'empresa': getattr(empresa, 'nombre', ''),
        'precio': f"{context.get('precio_desde') or 0:,.0f}",
        'h': getattr(context.get('sitio'), 'anticipacion_horas', ''),
    }
    return texto(clave, idioma, **{**datos, **kwargs})


@register.simple_tag(takes_context=True)
def t_tipo(context, categoria):
    return texto_tipo(categoria, context.get('idioma_actual', IDIOMA_DEFECTO))


@register.simple_tag(takes_context=True)
def t_color(context, color):
    return texto_color(color, context.get('idioma_actual', IDIOMA_DEFECTO))


@register.simple_tag(takes_context=True)
def horario(context, sitio):
    """El horario se escribe en el panel; si es el texto conocido, se traduce."""
    if sitio.horario == TEXTOS['horario_oficina']['es']:
        return texto('horario_oficina', context.get('idioma_actual', IDIOMA_DEFECTO))
    return sitio.horario


@register.simple_tag(takes_context=True)
def titulo_pagina(context, pagina):
    idioma = context.get('idioma_actual', IDIOMA_DEFECTO)
    if pagina.slug == 'contacto' and idioma != IDIOMA_DEFECTO and not (idioma == 'en' and pagina.titulo_en):
        return texto('con_titulo', idioma)
    return campo(context, pagina, 'titulo')


@register.simple_tag(takes_context=True)
def descripcion_web(context, vehiculo):
    return descripcion_vehiculo(vehiculo, context['empresa'], context.get('idioma_actual', IDIOMA_DEFECTO))


@register.simple_tag(takes_context=True)
def rasgos_vehiculo(context, vehiculo):
    idioma = context.get('idioma_actual', IDIOMA_DEFECTO)
    return [texto(f'rasgo_{r}', idioma) for r in uso_y_rasgos(vehiculo)[1]]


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
    """Campo del panel en el idioma actual: `<nombre>_en` para inglés. En los demás
    idiomas usa la traducción propia de los textos del inicio, luego inglés y español."""
    idioma = context.get('idioma_actual', IDIOMA_DEFECTO)
    valor_es = getattr(obj, nombre, '') or ''
    if valor_es and idioma not in ('es', 'en') and nombre in ('home_subtitulo', 'home_texto'):
        return t_ciudad(context, nombre)
    if idioma != IDIOMA_DEFECTO:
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
