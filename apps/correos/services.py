import logging
import re
from datetime import timedelta

from django.conf import settings
from django.core import signing
from django.core.mail import EmailMultiAlternatives, get_connection
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone

from apps.configuracion.models import ConfiguracionEmpresa
from apps.reservas.models import Reserva
from apps.sitio.models import ConfiguracionSitio
from apps.sitio.services import precio_desde

from .models import CorreoBaja, CorreoEnviado
from .plantillas import PIE, PLANTILLAS

logger = logging.getLogger(__name__)

# Un hosting compartido bloquea el buzón si salen demasiados correos seguidos.
MAX_POR_ENVIO = 25
MAX_POR_DIA = 60
# No repetir la misma plantilla a la misma persona en este tiempo.
DIAS_SIN_REPETIR = 30
SAL_BAJA = 'correos.baja'


class ErrorDeEnvio(Exception):
    pass


def base_publica():
    return f'https://{settings.DOMINIO_CANONICO}'


def url_baja(email):
    return base_publica() + reverse('correo_baja', args=[signing.dumps(email, salt=SAL_BAJA)])


def email_de_baja(token):
    """Correo del enlace de baja, o None si el enlace no es nuestro."""
    try:
        return signing.loads(token, salt=SAL_BAJA)
    except signing.BadSignature:
        return None


def plantillas_rellenas():
    """Plantillas con la empresa y el precio ya escritos; {nombre} queda para cada persona."""
    empresa = ConfiguracionEmpresa.obtener().nombre
    precio = precio_desde()

    def rellenar(texto):
        if precio is None:
            texto = re.sub(r',? (desde|from) USD\$ \{precio\} (al día|a day)', '', texto)
        return texto.replace('{empresa}', empresa).replace('{precio}', f'{precio or 0:,.0f}')

    return {
        clave: {
            'ayuda': p['ayuda'],
            **{i: {'asunto': rellenar(p[i]['asunto']), 'mensaje': rellenar(p[i]['mensaje'])} for i in ('es', 'en')},
        }
        for clave, p in PLANTILLAS.items()
    }


def personalizar(texto, nombre):
    nombre = (nombre.split() or [''])[0].title()
    if nombre:
        return texto.replace('{nombre}', nombre)
    return re.sub(r',?\s*\{nombre\}', '', texto)


def componer(plantilla, idioma, asunto, mensaje, nombre, email):
    """Devuelve (asunto, texto, html) para una persona."""
    datos = PLANTILLAS[plantilla]
    enlace = {
        'resena': ConfiguracionSitio.obtener().enlace_resenas,
        'flota': f'{base_publica()}/{"en/" if idioma == "en" else ""}flota/',
    }.get(datos['destino'], '')
    asunto = ' '.join(personalizar(asunto, nombre).split())  # un asunto no admite saltos de línea
    contexto = {
        'asunto': asunto,
        'mensaje': personalizar(mensaje, nombre).replace('\r\n', '\n').strip(),
        'idioma': idioma,
        'boton': datos[idioma]['boton'],
        'enlace': enlace,
        'empresa': ConfiguracionEmpresa.obtener(),
        'web': base_publica(),
        'pie': PIE[idioma],
        'baja': url_baja(email),
    }
    return (
        asunto,
        render_to_string('correos/correo.txt', contexto),
        render_to_string('correos/correo.html', contexto),
    )


def enviados_hoy():
    inicio = timezone.localtime().replace(hour=0, minute=0, second=0, microsecond=0)
    return CorreoEnviado.objects.filter(creado_en__gte=inicio, estado=CorreoEnviado.Estado.ENVIADO).count()


def separar_omitidos(plantilla, personas, repetir=False):
    """(a enviar, [(persona, motivo)]): quita bajas y a quien ya recibió lo mismo hace poco."""
    emails = [p['email'] for p in personas]
    bajas = set(CorreoBaja.objects.filter(email__in=emails).values_list('email', flat=True))
    recientes = set()
    if plantilla != 'libre' and not repetir:
        recientes = set(CorreoEnviado.objects.filter(
            email__in=emails, plantilla=plantilla, estado=CorreoEnviado.Estado.ENVIADO,
            creado_en__gte=timezone.now() - timedelta(days=DIAS_SIN_REPETIR),
        ).values_list('email', flat=True))
    enviar, omitidos = [], []
    for persona in personas:
        if persona['email'] in bajas:
            omitidos.append((persona, 'pidió no recibir más correos'))
        elif persona['email'] in recientes:
            omitidos.append((persona, f'ya lo recibió en los últimos {DIAS_SIN_REPETIR} días'))
        else:
            enviar.append(persona)
    return enviar, omitidos


def preparar_correo(plantilla, idioma, asunto, mensaje, persona, conexion=None):
    asunto, texto, html = componer(plantilla, idioma, asunto, mensaje, persona['nombre'], persona['email'])
    correo = EmailMultiAlternatives(
        asunto, texto, settings.DEFAULT_FROM_EMAIL, [persona['email']], connection=conexion,
        headers={
            'List-Unsubscribe': f'<{url_baja(persona["email"])}>',
            'List-Unsubscribe-Post': 'List-Unsubscribe=One-Click',
        },
    )
    correo.attach_alternative(html, 'text/html')
    return correo


def enviar_correos(plantilla, idioma, asunto, mensaje, personas, usuario=None):
    """Envía uno por uno (nadie ve los correos de los demás) y guarda cada resultado."""
    if not settings.DEFAULT_FROM_EMAIL:
        raise ErrorDeEnvio(
            'Falta configurar el correo del sistema: EMAIL_HOST_USER y EMAIL_HOST_PASSWORD en el archivo .env.'
        )
    conexion = get_connection(timeout=20)
    try:
        conexion.open()
    except Exception as exc:
        logger.exception('No se pudo conectar con el servidor de correo')
        raise ErrorDeEnvio('No se pudo conectar con el servidor de correo. No se envió nada.') from exc
    registros = []
    try:
        for persona in personas:
            correo = preparar_correo(plantilla, idioma, asunto, mensaje, persona, conexion)
            estado, error = CorreoEnviado.Estado.ENVIADO, ''
            try:
                correo.send()
            except Exception as exc:
                logger.exception('No se pudo enviar un correo del panel')
                estado, error = CorreoEnviado.Estado.ERROR, (str(exc) or type(exc).__name__)[:300]
            registros.append(CorreoEnviado.objects.create(
                email=persona['email'], nombre=persona['nombre'], cliente=persona.get('cliente'),
                plantilla=plantilla, idioma=idioma, asunto=correo.subject[:200],
                mensaje=personalizar(mensaje, persona['nombre']),
                estado=estado, error=error, enviado_por=usuario,
            ))
            if plantilla == 'resena' and not error and persona.get('cliente'):
                Reserva.objects.filter(
                    cliente=persona['cliente'], estado=Reserva.Estado.COMPLETADA, resena_pedida_en=None,
                ).update(resena_pedida_en=timezone.now())
    finally:
        conexion.close()
    return registros
