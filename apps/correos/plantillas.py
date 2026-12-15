"""Textos de los correos. Se pueden editar en el panel antes de enviar.

{nombre} se cambia por el nombre de cada persona; {empresa} y {precio}, al abrir el formulario.
"""

PLANTILLAS = {
    'resena': {
        'etiqueta': 'Pedir reseña',
        'ayuda': 'Solo para personas que ya rentaron: Google no permite reseñas de quien no ha sido cliente.',
        'destino': 'resena',
        'es': {
            'asunto': '¿Cómo te fue con nosotros?',
            'mensaje': (
                'Hola, {nombre}:\n\n'
                'Gracias por rentar con {empresa}. Esperamos que hayas tenido un buen viaje.\n\n'
                '¿Nos cuentas cómo te fue? Tu reseña en Google toma menos de un minuto y ayuda a otras personas '
                'a elegir dónde rentar.\n\n'
                '¡Gracias y te esperamos en tu próximo viaje!'
            ),
            'boton': 'Escribir mi reseña',
        },
        'en': {
            'asunto': 'How was your rental?',
            'mensaje': (
                'Hi {nombre},\n\n'
                'Thank you for renting with {empresa}. We hope you had a great trip.\n\n'
                'Could you tell us how it went? A Google review takes less than a minute and helps other people '
                'choose where to rent.\n\n'
                'Thank you, and see you on your next trip!'
            ),
            'boton': 'Write my review',
        },
    },
    'no_atendido': {
        'etiqueta': 'Solicitud sin atender',
        'ayuda': (
            'Para quien pidió una reserva y no fue atendido. Su comentario llega como respuesta al correo, no a Google.'
        ),
        'destino': 'flota',
        'es': {
            'asunto': 'Te debemos una disculpa',
            'mensaje': (
                'Hola, {nombre}:\n\n'
                'Nos enviaste una solicitud de reserva y no te atendimos como debíamos. Te pedimos disculpas.\n\n'
                'Si todavía necesitas un vehículo, responde a este correo con tus fechas y te ayudamos a elegirlo.\n\n'
                'También queremos mejorar: ¿nos cuentas cómo fue tu experiencia? Responde a este correo con tu '
                'comentario. Lo leemos y nos ayuda a atender mejor.\n\n'
                'Gracias por darnos otra oportunidad.'
            ),
            'boton': 'Ver vehículos disponibles',
        },
        'en': {
            'asunto': 'We owe you an apology',
            'mensaje': (
                'Hi {nombre},\n\n'
                'You sent us a booking request and we did not assist you as we should have. We are sorry.\n\n'
                'If you still need a vehicle, reply to this email with your dates and we will help you choose one.\n\n'
                'We also want to improve: could you tell us about your experience? Just reply to this email. '
                'We read every comment, and it helps us do better.\n\n'
                'Thank you for giving us another chance.'
            ),
            'boton': 'See available vehicles',
        },
    },
    'invitacion': {
        'etiqueta': 'Invitar a rentar',
        'ayuda': 'Para personas que todavía no han rentado y te dieron su correo o preguntaron.',
        'destino': 'flota',
        'es': {
            'asunto': 'Tu próximo vehículo en Santiago, desde USD$ {precio} al día',
            'mensaje': (
                'Hola, {nombre}:\n\n'
                'Somos {empresa}, en Santiago de los Caballeros, cerca del Aeropuerto del Cibao.\n\n'
                'Tenemos carros, jeepetas, vans y camionetas desde USD$ {precio} al día. En nuestra página ves el '
                'precio, las fotos y los días libres de cada vehículo.\n\n'
                '¿Tienes fechas en mente? Responde a este correo y te ayudamos a elegir.'
            ),
            'boton': 'Ver vehículos y precios',
        },
        'en': {
            'asunto': 'Your next car in Santiago, from USD$ {precio} a day',
            'mensaje': (
                'Hi {nombre},\n\n'
                'We are {empresa}, in Santiago, Dominican Republic, near Cibao International Airport (STI).\n\n'
                'We have cars, SUVs, vans and pickups from USD$ {precio} a day. Our website shows the price, photos '
                'and available days for each vehicle.\n\n'
                'Do you have dates in mind? Reply to this email and we will help you choose.'
            ),
            'boton': 'See vehicles and prices',
        },
    },
    'libre': {
        'etiqueta': 'Mensaje libre',
        'ayuda': 'Escribe tu propio asunto y mensaje.',
        'destino': '',
        'es': {'asunto': '', 'mensaje': 'Hola, {nombre}:\n\n', 'boton': ''},
        'en': {'asunto': '', 'mensaje': 'Hi {nombre},\n\n', 'boton': ''},
    },
}

IDIOMAS = (('es', 'Español'), ('en', 'Inglés'))

PIE = {
    'es': {
        'motivo': 'Recibes este correo porque nos diste tu correo o preguntaste por un vehículo.',
        'baja': 'No quiero recibir más correos',
    },
    'en': {
        'motivo': 'You are receiving this email because you gave us your address or asked about a vehicle.',
        'baja': 'I do not want to receive more emails',
    },
}
