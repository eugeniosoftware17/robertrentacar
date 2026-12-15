"""Mensaje de WhatsApp para pedir la reseña de Google al terminar una reserva."""
import re
from urllib.parse import quote

MENSAJES = {
    'es': (
        '¡Hola, {nombre}! Gracias por rentar el {vehiculo} con {empresa}. 🚗\n\n'
        '¿Nos ayudas con una reseña en Google? Toma menos de un minuto y ayuda a otras personas a conocernos:\n'
        '{enlace}\n\n'
        'Cuéntanos cómo te fue. ¡Te esperamos en tu próximo viaje!'
    ),
    'en': (
        'Hi {nombre}! Thank you for renting the {vehiculo} with {empresa}. 🚗\n\n'
        'Could you leave us a Google review? It takes less than a minute and helps other travelers find us:\n'
        '{enlace}\n\n'
        'Tell us how it went. See you on your next trip!'
    ),
}


def numero_whatsapp(telefono):
    """Solo dígitos con código de país, o '' si el número está incompleto."""
    telefono = (telefono or '').strip()
    digitos = re.sub(r'\D', '', telefono)
    if digitos.startswith('00'):
        digitos, telefono = digitos[2:], '+'
    # 809-555-0000 se guarda casi siempre sin el 1; «+» indica otro país, salvo que sea un código de RD.
    if len(digitos) == 10 and (not telefono.startswith('+') or digitos[:3] in ('809', '829', '849')):
        return f'1{digitos}'
    minimo = 10 if telefono.startswith('+') else 11
    return digitos if minimo <= len(digitos) <= 15 else ''


def url_pedir_resena(reserva, empresa, enlace, idioma='es'):
    numero = numero_whatsapp(reserva.cliente.telefono)
    if not numero:
        return ''
    texto = MENSAJES.get(idioma, MENSAJES['es']).format(
        nombre=(reserva.cliente.nombre.split() or [''])[0].title(),
        vehiculo=reserva.vehiculo.nombre_corto, empresa=empresa, enlace=enlace,
    )
    return f'https://wa.me/{numero}?text={quote(texto)}'


def url_resena_directa(nombre, telefono, empresa, enlace, idioma='es'):
    """Igual, para un cliente anterior que no tiene reserva en el sistema."""
    numero = numero_whatsapp(telefono)
    if not numero:
        return ''
    texto = MENSAJES.get(idioma, MENSAJES['es'])
    texto = texto.replace('rentar el {vehiculo} con', 'rentar con').replace('renting the {vehiculo} with', 'renting with')
    texto = texto.format(nombre=(nombre.split() or [''])[0].title(), empresa=empresa, enlace=enlace)
    return f'https://wa.me/{numero}?text={quote(texto)}'
