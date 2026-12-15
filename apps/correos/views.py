from django.contrib import messages
from django.contrib.auth.decorators import login_not_required
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from apps.configuracion.models import ConfiguracionEmpresa
from apps.core.utils import paginar_queryset
from apps.reservas.resenas import url_resena_directa
from apps.sitio.models import ConfiguracionSitio

from .forms import CorreoForm, ResenaWhatsappForm, clientes_con_correo
from .models import CorreoBaja, CorreoEnviado
from .plantillas import IDIOMAS, PLANTILLAS
from .services import (
    MAX_POR_DIA, ErrorDeEnvio, componer, email_de_baja, enviados_hoy, enviar_correos, plantillas_rellenas,
    separar_omitidos,
)


def lista(request):
    busqueda = request.GET.get('q', '').strip()
    tipo = request.GET.get('tipo', '')
    correos = CorreoEnviado.objects.all()
    if busqueda:
        correos = correos.filter(
            Q(email__icontains=busqueda) | Q(nombre__icontains=busqueda) | Q(asunto__icontains=busqueda)
        )
    if tipo in PLANTILLAS:
        correos = correos.filter(plantilla=tipo)
    page_obj = paginar_queryset(request, correos)
    query = request.GET.copy()
    query.pop('page', None)
    return render(request, 'correos/lista.html', {
        'page_title': 'Correos',
        'page_subtitle': 'Invitaciones y mensajes enviados',
        'page_obj': page_obj,
        'query_string': query.urlencode(),
        'total': page_obj.paginator.count,
        'busqueda': busqueda,
        'tipo': tipo,
        'tipos': [(k, v['etiqueta']) for k, v in PLANTILLAS.items()],
        'hoy': enviados_hoy(),
        'maximo': MAX_POR_DIA,
        'whatsapp_form': ResenaWhatsappForm(),
    })


def ver(request, pk):
    correo = get_object_or_404(CorreoEnviado.objects.select_related('enviado_por'), pk=pk)
    return render(request, 'correos/ver.html', {
        'page_title': 'Correo enviado',
        'page_subtitle': correo.email,
        'correo': correo,
    })


def _enviar(request, form):
    """Envía y avisa del resultado. Devuelve False si no hubo conexión."""
    datos = form.cleaned_data
    personas, omitidos = separar_omitidos(datos['plantilla'], datos['personas'], datos['repetir'])
    if personas:
        try:
            registros = enviar_correos(
                datos['plantilla'], datos['idioma'], datos['asunto'], datos['mensaje'], personas, request.user,
            )
        except ErrorDeEnvio as exc:
            form.add_error(None, str(exc))
            return False
        fallidos = [c for c in registros if c.estado == CorreoEnviado.Estado.ERROR]
        bien = len(registros) - len(fallidos)
        if bien:
            messages.success(request, '1 correo enviado.' if bien == 1 else f'{bien} correos enviados.')
        for correo in fallidos:
            messages.error(request, f'{correo.email}: no se pudo enviar.')
    for persona, motivo in omitidos:
        messages.warning(request, f'{persona["email"]}: no se envió, {motivo}.')
    return True


def nuevo(request):
    plantillas = plantillas_rellenas()
    if request.method == 'POST':
        form = CorreoForm(request.POST)
        if form.is_valid() and _enviar(request, form):
            return redirect('correos:lista')
    else:
        form = CorreoForm(initial={'plantilla': 'resena', 'idioma': 'es', **plantillas['resena']['es']})
    return render(request, 'correos/nuevo.html', {
        'page_title': 'Nuevo correo',
        'page_subtitle': 'Elige a quién escribirle y revisa el mensaje',
        'form': form,
        'clientes': clientes_con_correo(),
        'elegidos': request.POST.getlist('clientes'),
        'plantillas': plantillas,
        'hoy': enviados_hoy(),
        'maximo': MAX_POR_DIA,
    })


@require_POST
def vista_previa(request):
    plantilla, idioma = request.POST.get('plantilla'), request.POST.get('idioma')
    if plantilla not in PLANTILLAS or idioma not in dict(IDIOMAS):
        return redirect('correos:nuevo')
    html = componer(
        plantilla, idioma, request.POST.get('asunto', ''), request.POST.get('mensaje', ''), 'Ana', 'ana@ejemplo.com',
    )[2]
    return HttpResponse(html)


@require_POST
def resena_whatsapp(request):
    """Pide la reseña por WhatsApp a un cliente anterior que no está en el sistema."""
    form = ResenaWhatsappForm(request.POST)
    url = ''
    if form.is_valid():
        url = url_resena_directa(
            form.cleaned_data['nombre'], form.cleaned_data['telefono'], ConfiguracionEmpresa.obtener().nombre,
            ConfiguracionSitio.obtener().enlace_resenas, form.cleaned_data['idioma'],
        )
    if not url:
        messages.error(request, 'Escribe el nombre y el teléfono completo, con código de país si no es dominicano.')
        return redirect('correos:lista')
    return redirect(url)


# Sin CSRF: Gmail y otros envían aquí su botón «Cancelar suscripción». El enlace va firmado.
@csrf_exempt
@login_not_required
def baja(request, token):
    email = email_de_baja(token)
    listo = bool(email) and request.method == 'POST'
    if listo:
        CorreoBaja.objects.get_or_create(email=email)
    respuesta = render(request, 'correos/baja.html', {
        'email': email, 'listo': listo, 'empresa': ConfiguracionEmpresa.obtener(),
    }, status=200 if email else 404)
    respuesta['X-Robots-Tag'] = 'noindex'
    return respuesta
