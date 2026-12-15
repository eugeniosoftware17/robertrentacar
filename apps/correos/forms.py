from email.utils import getaddresses

from django import forms
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db.models import Count, Q

from apps.clientes.models import Cliente
from apps.reservas.models import Reserva

from .plantillas import IDIOMAS, PLANTILLAS
from .services import MAX_POR_DIA, MAX_POR_ENVIO, enviados_hoy


def clientes_con_correo():
    estados = Reserva.Estado
    return Cliente.objects.filter(activo=True).exclude(email='').annotate(
        rentas=Count('reservas', filter=Q(reservas__estado=estados.COMPLETADA)),
        sin_atender=Count(
            'reservas', filter=Q(reservas__estado=estados.PENDIENTE) | Q(reservas__requiere_contacto_web=True),
        ),
    ).order_by('nombre', 'apellido')


class CorreoForm(forms.Form):
    plantilla = forms.ChoiceField(
        label='Tipo de correo', choices=[(k, v['etiqueta']) for k, v in PLANTILLAS.items()],
        widget=forms.Select(attrs={'class': 'mod-input'}),
    )
    idioma = forms.ChoiceField(label='Idioma', choices=IDIOMAS, widget=forms.Select(attrs={'class': 'mod-input'}))
    clientes = forms.ModelMultipleChoiceField(queryset=Cliente.objects.none(), required=False)
    otros = forms.CharField(
        label='Agregar otros correos', required=False, max_length=5000,
        widget=forms.Textarea(attrs={
            'class': 'mod-input mod-textarea', 'rows': 3, 'placeholder': 'ana@correo.com\nLuis Pérez <luis@correo.com>',
        }),
    )
    ya_rentaron = forms.BooleanField(
        label='Confirmo que los correos agregados son de personas que ya rentaron', required=False,
    )
    asunto = forms.CharField(label='Asunto', max_length=180, widget=forms.TextInput(attrs={'class': 'mod-input'}))
    mensaje = forms.CharField(
        label='Mensaje', max_length=8000,
        widget=forms.Textarea(attrs={'class': 'mod-input mod-textarea', 'rows': 12}),
    )
    repetir = forms.BooleanField(label='Enviar aunque ya lo hayan recibido en los últimos 30 días', required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['clientes'].queryset = clientes_con_correo()

    def clean_otros(self):
        personas = []
        for linea in self.cleaned_data['otros'].replace(';', '\n').splitlines():
            if not linea.strip():
                continue
            for nombre, email in getaddresses([linea]):
                try:
                    validate_email(email)
                except ValidationError:
                    raise ValidationError(f'Este correo no es válido: {linea.strip()}')
                personas.append({'nombre': nombre.strip()[:200], 'email': email.lower()})
        return personas

    def clean(self):
        datos = super().clean()
        if 'otros' not in datos or 'clientes' not in datos:
            return datos
        resena = datos.get('plantilla') == 'resena'
        personas = {}
        for cliente in datos['clientes']:
            if resena and not cliente.rentas:
                self.add_error(None, f'{cliente.nombre_completo} no tiene una renta completada: usa otro tipo de correo.')
            personas[cliente.email.lower()] = {
                'nombre': cliente.nombre, 'email': cliente.email.lower(), 'cliente': cliente,
            }
        if resena and datos['otros'] and not datos.get('ya_rentaron'):
            self.add_error('ya_rentaron', 'Google solo acepta reseñas de personas que ya fueron clientes.')
        conocidos = {
            c.email.lower(): c for c in Cliente.objects.filter(email__in=[p['email'] for p in datos['otros']])
        }
        for persona in datos['otros']:
            cliente = conocidos.get(persona['email'])
            nombre = persona['nombre'] or (cliente.nombre if cliente else '')
            personas.setdefault(persona['email'], {**persona, 'nombre': nombre, 'cliente': cliente})

        if not personas:
            self.add_error(None, 'Elige al menos un cliente o agrega un correo.')
        elif len(personas) > MAX_POR_ENVIO:
            self.add_error(None, f'Son {len(personas)} correos: envía máximo {MAX_POR_ENVIO} a la vez.')
        elif enviados_hoy() + len(personas) > MAX_POR_DIA:
            self.add_error(None, f'Se pasa del límite de {MAX_POR_DIA} correos al día, que evita caer en spam.')
        datos['personas'] = list(personas.values())
        return datos


class ResenaWhatsappForm(forms.Form):
    nombre = forms.CharField(
        label='Nombre', max_length=60, widget=forms.TextInput(attrs={'class': 'mod-input', 'placeholder': 'Ana'}),
    )
    telefono = forms.CharField(
        label='Teléfono', max_length=25,
        widget=forms.TextInput(attrs={'class': 'mod-input', 'placeholder': '809-555-1234', 'inputmode': 'tel'}),
    )
    idioma = forms.ChoiceField(label='Idioma', choices=IDIOMAS, widget=forms.Select(attrs={'class': 'mod-input'}))
