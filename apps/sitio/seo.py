import json
import textwrap

from .i18n import IDIOMA_DEFECTO, IDIOMAS, idioma_actual, texto, texto_categoria, texto_transmision
from .rasgos import uso_y_rasgos
from .zonas import ZONAS

# Clave pública de IndexNow (Bing, Yandex...): se publica en /<clave>.txt para probar que el sitio es nuestro.
CLAVE_INDEXNOW = '6926917e03eb4fed54943025a30bd1c7'


def versiones_idioma(request):
    """La misma página en cada idioma, para el selector y las etiquetas hreflang."""
    actual = idioma_actual(request)
    ruta = request.path
    if actual != IDIOMA_DEFECTO and ruta.startswith(f'/{actual}/'):
        ruta = ruta[len(actual) + 1:]
    return [
        {
            'codigo': codigo,
            'nombre': nombre,
            'ruta': ruta if codigo == IDIOMA_DEFECTO else f'/{codigo}{ruta}',
            'activo': codigo == actual,
        }
        for codigo, nombre in IDIOMAS
    ]


def _ciudad(empresa, idioma):
    return empresa.ciudad or texto('seo_ciudad_defecto', idioma)


def cortar(descripcion):
    """Máximo de 160 caracteres sin partir una palabra."""
    return textwrap.shorten(descripcion, width=160, placeholder='…')


def _json_ld(datos):
    # Evita que un texto del panel pueda cerrar la etiqueta <script>.
    return json.dumps(datos, ensure_ascii=False).replace('<', '\\u003c')


def descripcion_vehiculo(vehiculo, empresa, idioma=IDIOMA_DEFECTO):
    """Descripción del panel en es/en; en los demás idiomas se arma con sus datos."""
    if idioma == IDIOMA_DEFECTO:
        return vehiculo.descripcion_web.strip()
    if idioma == 'en' and vehiculo.descripcion_web_en.strip():
        return vehiculo.descripcion_web_en.strip()
    uso, _ = uso_y_rasgos(vehiculo)
    partes = [texto(
        'veh_descripcion_auto', idioma,
        vehiculo=vehiculo.nombre_corto,
        categoria=texto_categoria(vehiculo.categoria, idioma),
        transmision=texto_transmision(vehiculo.transmision, idioma),
        ciudad=_ciudad(empresa, idioma),
        precio=f'{vehiculo.tarifa_diaria:,.0f}',
    )]
    if uso:
        partes.append(texto(f'uso_{uso}', idioma))
    return ' '.join(partes)


def meta_descripcion_home(empresa, sitio, idioma=IDIOMA_DEFECTO, precio=None):
    del_panel = {'es': sitio.meta_descripcion, 'en': sitio.meta_descripcion_en}.get(idioma)
    if del_panel:
        return del_panel
    if precio is None:
        return texto('home_lead_defecto', idioma)
    return cortar(texto('meta_home', idioma, ciudad=_ciudad(empresa, idioma), precio=f'{precio:,.0f}'))


def datos_estructurados_empresa(empresa, sitio, request, descripcion, precio=None):
    """JSON-LD del negocio: le dice a los buscadores dónde está y qué zona atiende."""
    raiz = f'{request.scheme}://{request.get_host()}/'
    datos = {
        '@context': 'https://schema.org',
        # AutoRental ya es un LocalBusiness; se declaran ambos porque algunas herramientas solo buscan el general.
        '@type': ['AutoRental', 'LocalBusiness'],
        '@id': f'{raiz}#empresa',
        'name': empresa.nombre,
        'description': descripcion,
        'url': raiz,
        'address': {
            '@type': 'PostalAddress',
            'streetAddress': empresa.direccion,
            'addressLocality': empresa.ciudad,
            'addressCountry': 'DO',
        },
        'areaServed': [
            {'@type': 'City', 'name': empresa.ciudad or 'Santiago de los Caballeros'},
            {'@type': 'Airport', 'name': 'Aeropuerto Internacional del Cibao', 'iataCode': 'STI'},
            *({'@type': 'AdministrativeArea', 'name': f'Provincia {nombre}'} for _, nombre in ZONAS),
            {'@type': 'Country', 'name': 'República Dominicana'},
        ],
    }
    if empresa.telefono:
        datos['telephone'] = empresa.telefono
    if sitio.tiene_logo:
        datos['image'] = datos['logo'] = request.build_absolute_uri(sitio.logo.url)
    if precio is not None:
        datos['priceRange'] = f'Desde USD$ {precio:,.0f} por día'
    redes = [
        getattr(sitio, red) for red in ('instagram', 'facebook', 'tiktok', 'youtube', 'twitter')
        if getattr(sitio, f'mostrar_{red}', False) and getattr(sitio, red, '')
    ]
    if redes:
        datos['sameAs'] = redes
    return _json_ld(datos)


def datos_estructurados_vehiculo(vehiculo, descripcion, request):
    """JSON-LD de la ficha. Se arma en Python porque en la plantilla los números
    salen con formato local («40,00») y Google los rechaza."""
    datos = {
        '@context': 'https://schema.org',
        '@type': 'Product',
        'name': vehiculo.nombre_corto,
        'description': descripcion,
        'sku': f'VEH-{vehiculo.pk:04d}',
        'brand': {'@type': 'Brand', 'name': vehiculo.marca},
        'offers': {
            '@type': 'Offer',
            'priceCurrency': 'USD',
            'price': f'{vehiculo.tarifa_diaria:.2f}',
            'availability': 'https://schema.org/InStock',
            'url': request.build_absolute_uri(vehiculo.get_absolute_url()),
        },
    }
    imagenes = [request.build_absolute_uri(foto.url) for foto in vehiculo.fotos_para_web()]
    if imagenes:
        datos['image'] = imagenes
    return _json_ld(datos)


def meta_descripcion_vehiculo(vehiculo, empresa, idioma=IDIOMA_DEFECTO):
    base = texto(
        'meta_vehiculo', idioma,
        vehiculo=vehiculo.nombre_corto,
        precio=f'{vehiculo.tarifa_diaria:,.0f}',
        ciudad=_ciudad(empresa, idioma),
        categoria=texto_categoria(vehiculo.categoria, idioma),
        transmision=texto_transmision(vehiculo.transmision, idioma),
    )
    if idioma in ('es', 'en'):
        extra = descripcion_vehiculo(vehiculo, empresa, idioma)
    else:
        uso, _ = uso_y_rasgos(vehiculo)
        extra = texto(f'uso_{uso}', idioma) if uso else ''
    return cortar(f'{base} {extra}')


def meta_descripcion_flota(empresa, idioma=IDIOMA_DEFECTO):
    return cortar(texto('meta_flota', idioma, empresa=empresa.nombre, ciudad=_ciudad(empresa, idioma)))
