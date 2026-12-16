import json
import os
from datetime import date, timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_not_required
from django.core.files.storage import default_storage
from django.core.mail import send_mail
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify
from django.utils.translation import override
from django.views.decorators.http import require_GET

HOME_PREVIEW_SESSION_KEY = 'sitio_home_preview'
PAGINA_PREVIEW_SESSION_KEY = 'sitio_pagina_preview'
SITIO_PREVIEW_IMAGENES = ('home_fondo_imagen', 'logo', 'favicon')

from apps.configuracion.models import ConfiguracionEmpresa
from apps.core.permisos import es_admin_sistema
from apps.vehiculos.models import CategoriaVehiculo, DireccionAnterior, Vehiculo

from .forms import ConfiguracionSitioForm, PaginaInformativaForm, ResenaForm, ReservaWebForm
from .i18n import CODIGOS, IDIOMA_DEFECTO, IDIOMAS, TEXTOS, idioma_actual, texto, texto_tipo
from .models import ENLACE_PERFIL_GOOGLE, ConfiguracionSitio, PaginaInformativa, Resena
from .privacidad import ACTUALIZADA, SECCIONES
from .seo import (
    CLAVE_INDEXNOW,
    cortar,
    datos_estructurados_empresa,
    datos_estructurados_vehiculo,
    meta_descripcion_flota,
    meta_descripcion_home,
    meta_descripcion_vehiculo,
)
from .services import (
    tipos_publicos,
    bloques_mantenimiento_dia,
    demasiados_intentos_reserva,
    fechas_ocupadas,
    filtrar_por_disponibilidad,
    nombre_para_titulo,
    precio_desde,
    rotar_vehiculos,
    vehiculos_portada,
    vehiculo_reservable,
    vehiculos_publicos,
    vehiculos_relacionados,
)
from .zonas import ZONAS


def _contexto_publico(request):
    empresa = ConfiguracionEmpresa.obtener()
    sitio = ConfiguracionSitio.obtener()
    paginas = PaginaInformativa.objects.filter(publicada=True, en_menu=True)
    idioma = idioma_actual(request)
    precio = precio_desde()
    return {
        'empresa': empresa,
        'sitio': sitio,
        'favicon_url': sitio.url_favicon(),
        'menu_paginas': paginas,
        'menu_tipos': tipos_publicos(),
        'idioma': idioma,
        'precio_desde': precio,
        # Para títulos cortos: «Santiago de los Caballeros» no cabe junto al nombre de un vehículo.
        'ciudad_corta': empresa.ciudad.split(' de los ')[0] or texto('seo_ciudad_defecto', idioma),
        'datos_negocio': datos_estructurados_empresa(
            empresa, sitio, request, meta_descripcion_home(empresa, sitio, idioma, precio), precio,
        ),
    }


def _limite_destacados_home(sitio):
    try:
        cantidad = int(getattr(sitio, 'home_destacados_cantidad', 6) or 6)
    except (TypeError, ValueError):
        cantidad = 6
    return max(1, min(cantidad, 24))


def _contexto_home(request, sitio=None):
    ctx = _contexto_publico(request)
    if sitio is not None:
        ctx['sitio'] = sitio
    publicos = vehiculos_publicos()
    limite = _limite_destacados_home(ctx['sitio'])
    ctx['destacados'] = vehiculos_portada(limite)
    ctx['total_vehiculos'] = publicos.count()
    if ctx['sitio'].mostrar_resenas:
        # Primero las que tienen texto; dentro de cada grupo, las más recientes.
        ctx['resenas'] = sorted(Resena.objects.filter(visible=True), key=lambda r: not r.texto)
        ctx['enlace_perfil_google'] = ENLACE_PERFIL_GOOGLE
    ctx['meta_description'] = meta_descripcion_home(
        ctx['empresa'], ctx['sitio'], ctx['idioma'], ctx['precio_desde'],
    )
    return ctx


def _serializar_home_preview(form, request, config):
    sitio = form.save(commit=False)
    if form.cleaned_data.get('quitar_home_fondo'):
        sitio.home_fondo_imagen = None
    elif not request.FILES.get('home_fondo_imagen') and config.home_fondo_imagen:
        sitio.home_fondo_imagen = config.home_fondo_imagen

    if request.FILES.get('home_fondo_imagen'):
        uploaded = request.FILES['home_fondo_imagen']
        ext = os.path.splitext(uploaded.name)[1].lower() or '.jpg'
        path = default_storage.save(
            f'sitio/preview/{request.user.pk}/fondo{ext}',
            uploaded,
        )
        sitio.home_fondo_imagen.name = path

    if form.cleaned_data.get('quitar_logo'):
        sitio.logo = None
    elif not request.FILES.get('logo') and config.logo:
        sitio.logo = config.logo

    if request.FILES.get('logo'):
        uploaded = request.FILES['logo']
        ext = os.path.splitext(uploaded.name)[1].lower() or '.png'
        path = default_storage.save(
            f'sitio/preview/{request.user.pk}/logo{ext}',
            uploaded,
        )
        sitio.logo.name = path

    if form.cleaned_data.get('quitar_favicon'):
        sitio.favicon = None
    elif not request.FILES.get('favicon') and config.favicon:
        sitio.favicon = config.favicon

    if request.FILES.get('favicon'):
        uploaded = request.FILES['favicon']
        ext = os.path.splitext(uploaded.name)[1].lower() or '.png'
        path = default_storage.save(
            f'sitio/preview/{request.user.pk}/favicon{ext}',
            uploaded,
        )
        sitio.favicon.name = path

    data = {}
    for field in sitio._meta.fields:
        if field.name == 'id':
            continue
        value = getattr(sitio, field.name)
        if field.name in SITIO_PREVIEW_IMAGENES:
            data[field.name] = value.name if value else ''
        elif isinstance(value, bool):
            data[field.name] = value
        elif value is None:
            data[field.name] = ''
        else:
            data[field.name] = value
    return data


def _sitio_desde_preview(data):
    sitio = ConfiguracionSitio.obtener()
    for field in sitio._meta.fields:
        if field.name in ('id', *SITIO_PREVIEW_IMAGENES):
            continue
        if field.name not in data:
            continue
        setattr(sitio, field.name, field.to_python(data[field.name]))

    for img_field in SITIO_PREVIEW_IMAGENES:
        path = data.get(img_field) or ''
        if path:
            getattr(sitio, img_field).name = path
        else:
            setattr(sitio, img_field, None)
    return sitio


def _serializar_pagina_preview(form, pk=None):
    pagina = form.save(commit=False)
    return {
        'pk': pk,
        'slug': pagina.slug,
        'titulo': pagina.titulo,
        'contenido': pagina.contenido,
        'css_extra': pagina.css_extra or '',
        'js_extra': pagina.js_extra or '',
        'publicada': pagina.publicada,
        'en_menu': pagina.en_menu,
        'orden': pagina.orden,
    }


def _pagina_desde_preview(data):
    pk = data.get('pk')
    if pk:
        pagina = PaginaInformativa.objects.filter(pk=pk).first() or PaginaInformativa()
    else:
        pagina = PaginaInformativa()

    for field in PaginaInformativa._meta.fields:
        if field.name == 'id':
            continue
        if field.name not in data:
            continue
        setattr(pagina, field.name, field.to_python(data[field.name]))
    return pagina


def _url_panel_pagina_preview(preview):
    pk = preview.get('pk')
    if pk:
        return reverse('sitio_web:panel_pagina_editar', kwargs={'pk': pk})
    return reverse('sitio_web:panel_pagina_crear')


@login_not_required
def home(request):
    return render(request, 'sitio/home.html', _contexto_home(request))


@login_not_required
def flota(request):
    categoria = request.GET.get('categoria', '')
    if categoria and not CategoriaVehiculo.activas().filter(slug=categoria).exists():
        # Enlaces viejos que Google conserva: «Sedán» pasa a «sedan» y una categoría
        # que no existe lleva a toda la flota, en vez de una página vacía.
        params = request.GET.copy()
        del params['categoria']
        normalizada = slugify(categoria)
        if CategoriaVehiculo.activas().filter(slug=normalizada).exists():
            params['categoria'] = normalizada
        consulta = params.urlencode()
        # Temporal (302): la categoría podría crearse más adelante.
        return redirect(reverse('sitio:flota') + (f'?{consulta}' if consulta else ''))
    return _pagina_flota(request, categoria)


@login_not_required
def tipo(request, slug):
    """Página propia de cada tipo («Renta de jeepetas en Santiago») para los buscadores."""
    categoria = tipos_publicos().filter(slug=slug).first()
    if categoria is None:
        return redirect('sitio:flota')
    if categoria.slug != slug:
        return redirect('sitio:tipo', slug=categoria.slug, permanent=True)
    return _pagina_flota(request, slug, categoria)


@login_not_required
def aeropuerto(request):
    return _pagina_destino(request, 'sitio/aeropuerto.html', 'aer_meta')


@login_not_required
def puerto_plata(request):
    return _pagina_destino(request, 'sitio/puerto_plata.html', 'pop_meta')


@login_not_required
def cibao(request):
    return _pagina_destino(request, 'sitio/cibao.html', 'zon_meta', zonas=ZONAS)


@login_not_required
def precios(request):
    """Tarifas tomadas del sistema: al cambiar un precio en el panel, cambia aquí."""
    vehiculos = sorted(
        vehiculos_publicos().select_related('categoria'), key=lambda v: (v.tarifa_diaria, v.nombre_corto),
    )
    if not vehiculos:
        return redirect('sitio:flota')
    filas = [{'vehiculo': v, 'dia': v.tarifa_diaria, 'semana': v.tarifa_diaria * 7, 'mes': v.tarifa_diaria * 30} for v in vehiculos]
    tipos = {}
    for fila in filas:  # van de menor a mayor precio: la primera de cada tipo es la más baja
        tipos.setdefault(fila['vehiculo'].categoria_id, fila)
    return _pagina_destino(
        request, 'sitio/precios.html', 'pre_meta', filas=filas, tipos_precio=tipos.values(), mas_barato=vehiculos[0],
    )


@login_not_required
def privacidad(request):
    ctx = _contexto_publico(request)
    ctx['meta_description'] = texto('pri_meta', ctx['idioma'])
    ctx['actualizada'] = ACTUALIZADA
    ctx['secciones'] = [(f'pri_{s}_titulo', f'pri_{s}') for s in SECCIONES]
    return render(request, 'sitio/privacidad.html', ctx)


def _pagina_destino(request, plantilla, clave_meta, **extra):
    ctx = {**_contexto_publico(request), **extra}
    if ctx['precio_desde'] is None:
        return redirect('sitio:flota')
    ctx['vehiculos'] = vehiculos_portada(6)
    ctx['meta_description'] = cortar(
        texto(clave_meta, ctx['idioma'], precio=f"{ctx['precio_desde']:,.0f}")
    )
    return render(request, plantilla, ctx)


def _pagina_flota(request, categoria, tipo_actual=None):
    ctx = _contexto_publico(request)
    transmision = request.GET.get('transmision', '')
    fecha_inicio = request.GET.get('desde', '')
    fecha_fin = request.GET.get('hasta', '')

    fi = ff = None
    try:
        if fecha_inicio:
            fi = date.fromisoformat(fecha_inicio)
        if fecha_fin:
            ff = date.fromisoformat(fecha_fin)
    except ValueError:
        fi = ff = None

    disponibles = vehiculos_publicos()
    if fi and ff:
        disponibles = filtrar_por_disponibilidad(disponibles, fi, ff)

    qs = disponibles
    if categoria:
        qs = qs.filter(categoria__slug=categoria)
    if transmision:
        qs = qs.filter(transmision=transmision)

    recomendados = []
    if categoria or transmision:
        # Los demás vehículos libres en esas fechas, para no dejar la búsqueda vacía.
        recomendados = disponibles.exclude(pk__in=[v.pk for v in qs])

    ctx.update({
        'page_title': 'Flota',
        'vehiculos': rotar_vehiculos(qs),
        'recomendados': rotar_vehiculos(recomendados),
        'categoria_filtro': categoria,
        'transmision_filtro': transmision,
        'fecha_inicio': fecha_inicio,
        'fecha_fin': fecha_fin,
        'categorias': CategoriaVehiculo.activas(),
        'transmisiones': Vehiculo.Transmision.choices,
        'meta_description': meta_descripcion_flota(ctx['empresa'], ctx['idioma']),
    })
    if tipo_actual:
        idioma = ctx['idioma']
        ctx['tipo_actual'] = tipo_actual
        ctx['precio_desde'] = precio_desde(vehiculos_publicos().filter(categoria=tipo_actual))
        titulo = texto(
            'tipo_titulo', idioma, tipo=texto_tipo(tipo_actual, idioma),
            ciudad=ctx['empresa'].ciudad or texto('seo_ciudad_defecto', idioma),
        )
        ctx['tipo_titulo'] = titulo[:1].upper() + titulo[1:]
        if f'sub_{tipo_actual.slug}' in TEXTOS:
            ctx['tipo_subtitulo'] = texto(f'sub_{tipo_actual.slug}', idioma)
        ctx['meta_description'] = cortar(
            f"{ctx['tipo_titulo']}. {texto('tipo_lead', idioma, precio=format(ctx['precio_desde'], ',.0f'))}"
        )
    elif categoria and (propia := tipos_publicos().filter(slug=categoria).first()):
        # El filtro de una categoría muestra lo mismo que su página propia. Se usa el slug guardado
        # porque MySQL no distingue mayúsculas: «Lujo» también encuentra «lujo».
        ctx['canonica'] = reverse('sitio:tipo', kwargs={'slug': propia.slug})
    return render(request, 'sitio/flota.html', ctx)


@login_not_required
def vehiculo_detalle(request, slug):
    vehiculo = Vehiculo.objects.filter(slug=slug).first()
    if vehiculo is None:
        anterior = DireccionAnterior.objects.select_related('vehiculo').filter(slug=slug).first()
        if anterior:
            return redirect(anterior.vehiculo, permanent=True)
    ctx = _contexto_publico(request)
    if vehiculo is None or not vehiculo_reservable(vehiculo):
        publicos = rotar_vehiculos(vehiculos_publicos())
        if vehiculo:
            # Con foto primero y, entre ellos, los de la categoría que buscaba.
            publicos.sort(key=lambda v: (not v.fotos_para_web(), v.categoria_id != vehiculo.categoria_id))
        ctx['recomendados'] = publicos[:6]
        return render(request, 'sitio/no_disponible.html', ctx, status=404)

    hoy = timezone.localdate()
    hasta = hoy + timedelta(days=365)
    tarifa = vehiculo.tarifa_diaria
    ctx.update({
        'vehiculo': vehiculo,
        'nombre_titulo': nombre_para_titulo(vehiculo, ctx['idioma']),
        'ocupadas_json': json.dumps(fechas_ocupadas(vehiculo, hoy, hasta)),
        'mantenimiento_json': json.dumps(bloques_mantenimiento_dia(vehiculo, hoy, hasta)),
        'fecha_min': hoy.isoformat(),
        'relacionados': vehiculos_relacionados(vehiculo, idioma=ctx['idioma']),
        'tarifa_semanal': tarifa * 7,
        'tarifa_mensual': tarifa * 30,
        'meta_description': meta_descripcion_vehiculo(vehiculo, ctx['empresa'], ctx['idioma']),
        'wa_msg': texto('wa_vehiculo', ctx['idioma'], vehiculo=vehiculo.nombre_corto, ref=vehiculo.placa),
    })
    ctx['datos_estructurados'] = datos_estructurados_vehiculo(vehiculo, ctx['meta_description'], request)
    return render(request, 'sitio/vehiculo_detalle.html', ctx)


@login_not_required
def vehiculo_detalle_legacy(request, pk):
    vehiculo = get_object_or_404(Vehiculo, pk=pk)
    return redirect('sitio:vehiculo', slug=vehiculo.slug, permanent=True)


@login_not_required
@require_GET
def api_disponibilidad(request, slug):
    vehiculo = get_object_or_404(Vehiculo, slug=slug)
    if not vehiculo_reservable(vehiculo):
        return JsonResponse({'error': 'no_publicado'}, status=404)

    try:
        anio = int(request.GET.get('anio', timezone.localdate().year))
        mes = int(request.GET.get('mes', timezone.localdate().month))
        primer = date(anio, mes, 1)
        if mes == 12:
            ultimo = date(anio + 1, 1, 1) - timedelta(days=1)
        else:
            ultimo = date(anio, mes + 1, 1) - timedelta(days=1)
    except (TypeError, ValueError):
        return JsonResponse({'error': 'mes_invalido'}, status=400)

    return JsonResponse({
        'ocupadas': fechas_ocupadas(vehiculo, primer, ultimo),
        'mantenimiento': bloques_mantenimiento_dia(vehiculo, primer, ultimo),
    })


@login_not_required
def pagina(request, slug):
    ctx = _contexto_publico(request)
    pagina_obj = get_object_or_404(PaginaInformativa, slug=slug, publicada=True)
    ctx['pagina'] = pagina_obj
    idioma = ctx['idioma']
    if slug == 'contacto':
        ctx['es_contacto'] = True
        ctx['mostrar_contenido'] = idioma == 'es' or (idioma == 'en' and pagina_obj.contenido_en)
    else:
        # Solo se ofrecen a los buscadores los idiomas en que la página está escrita.
        ctx['mostrar_contenido'] = True
        ctx['idiomas_pagina'] = ['es', 'en'] if pagina_obj.contenido_en else ['es']
        ctx['sin_traduccion'] = idioma not in ctx['idiomas_pagina']
    ctx['meta_description'] = f"{ctx['empresa'].nombre}. {texto('cerca_aeropuerto', idioma)}"
    return render(request, 'sitio/pagina.html', ctx)


def _notificar_reserva_nueva(reserva, config_sitio, request):
    destinatarios = [
        correo.strip()
        for correo in config_sitio.email_notificaciones.split(',')
        if correo.strip()
    ]
    if not destinatarios:
        return
    url_panel = request.build_absolute_uri(
        reverse('reservas:editar', kwargs={'pk': reserva.pk})
    )
    mensaje = (
        f'Nueva reserva recibida:\n\n'
        f'Cliente: {reserva.cliente.nombre} {reserva.cliente.apellido}\n'
        f'Teléfono: {reserva.cliente.telefono}\n'
        f'Idioma del cliente: {dict(IDIOMAS)[idioma_actual(request)]}\n'
        f'Vehículo: {reserva.vehiculo.nombre_corto}\n'
        f'Desde: {reserva.fecha_inicio}\n'
        f'Hasta: {reserva.fecha_fin}\n'
        f'Días: {reserva.dias}\n'
        f'Total estimado: USD$ {reserva.precio_total}\n\n'
        f'Ver reserva en el panel:\n{url_panel}\n'
    )
    try:
        send_mail(
            subject=f'Nueva reserva — {reserva.vehiculo.nombre_corto}',
            message=mensaje,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=destinatarios,
            fail_silently=True,
        )
    except Exception:
        pass


@login_not_required
def reservar(request, slug):
    ctx = _contexto_publico(request)
    vehiculo = get_object_or_404(Vehiculo, slug=slug)
    if not vehiculo_reservable(vehiculo):
        return redirect('sitio:flota')

    initial = {
        'fecha_inicio': request.GET.get('desde', ''),
        'fecha_fin': request.GET.get('hasta', ''),
    }

    if request.method == 'POST':
        if demasiados_intentos_reserva(request):
            ctx.update({
                'form': ReservaWebForm(vehiculo=vehiculo, initial=initial, idioma=ctx['idioma']),
                'vehiculo': vehiculo,
                'error_limite': texto('err_limite', ctx['idioma']),
            })
            return render(request, 'sitio/reservar.html', ctx, status=429)
        form = ReservaWebForm(request.POST, vehiculo=vehiculo, idioma=ctx['idioma'])
        if form.is_valid():
            reserva = form.guardar_reserva()
            config_sitio = ConfiguracionSitio.obtener()
            _notificar_reserva_nueva(reserva, config_sitio, request)
            ctx['reserva'] = reserva
            del_panel = {
                'es': config_sitio.mensaje_reserva_exito,
                'en': config_sitio.mensaje_reserva_exito_en,
            }.get(ctx['idioma'])
            ctx['mensaje'] = del_panel or texto('res_mensaje_exito', ctx['idioma'])
            ctx['wa_msg'] = texto(
                'wa_reserva', ctx['idioma'], n=reserva.pk, vehiculo=reserva.vehiculo.nombre_corto,
                desde=reserva.fecha_inicio.strftime('%d/%m/%Y'), hasta=reserva.fecha_fin.strftime('%d/%m/%Y'),
            )
            return render(request, 'sitio/reserva_exito.html', ctx)
    else:
        form = ReservaWebForm(vehiculo=vehiculo, initial=initial, idioma=ctx['idioma'])

    ctx.update({'form': form, 'vehiculo': vehiculo})
    return render(request, 'sitio/reservar.html', ctx)


# ——— Panel ———

CAMPOS_PESTANA_SITIO = {
    'marca': {'logo', 'quitar_logo', 'favicon', 'quitar_favicon', 'mostrar_nombre_junto_logo'},
    'inicio': {
        'home_titulo', 'home_titulo_en', 'home_subtitulo', 'home_subtitulo_en',
        'home_texto', 'home_texto_en', 'horario', 'meta_descripcion', 'meta_descripcion_en',
        'home_diseno', 'home_fondo_imagen', 'quitar_home_fondo', 'home_fondo_opacidad',
        'home_fondo_tamano', 'home_fondo_posicion', 'home_mostrar_panel',
        'home_mostrar_categorias', 'home_mostrar_destacados', 'home_destacados_cantidad', 'home_mostrar_cta',
        'home_mostrar_contador', 'home_mostrar_redes_hero',
        'servicio_24h', 'entrega_aeropuertos', 'mostrar_resenas',
        'resena_calificacion', 'resena_cantidad', 'resena_enlace',
    },
    'contacto': {
        'whatsapp', 'whatsapp_mensaje', 'whatsapp_flotante', 'mostrar_whatsapp',
        'horario', 'mostrar_pie_copyright',
        'instagram', 'mostrar_instagram', 'facebook', 'mostrar_facebook',
        'tiktok', 'mostrar_tiktok', 'youtube', 'mostrar_youtube',
        'twitter', 'mostrar_twitter',
    },
    'reservas': {
        'reserva_auto_confirmar', 'anticipacion_horas', 'bloquear_mantenimiento',
        'email_notificaciones', 'mensaje_reserva_exito', 'mensaje_reserva_exito_en',
    },
    'avanzado': {'home_html_extra', 'css_global', 'js_global'},
}


def _pestana_con_errores(form):
    for field in form.errors:
        for pestana, campos in CAMPOS_PESTANA_SITIO.items():
            if field in campos:
                return pestana
    return 'inicio'


def _resumen_sitio(config, paginas):
    publicadas = paginas.filter(publicada=True).count()
    return {
        'logo_ok': bool(config.logo),
        'favicon_ok': bool(config.favicon),
        'whatsapp_ok': config.whatsapp_activo,
        'paginas_publicadas': publicadas,
        'paginas_total': paginas.count(),
        'vehiculos_web': vehiculos_publicos().count(),
        'auto_confirmar': config.reserva_auto_confirmar,
    }


def panel_index(request):
    config = ConfiguracionSitio.obtener()
    paginas = PaginaInformativa.objects.all()
    pestana_activa = 'inicio'
    restringir_avanzado = not es_admin_sistema(request.user)

    if request.method == 'POST':
        form = ConfiguracionSitioForm(
            request.POST, request.FILES, instance=config, restringir_avanzado=restringir_avanzado,
        )
        pestana_activa = request.POST.get('pestana_activa', 'inicio')
        if 'vista_previa_home' in request.POST:
            if form.is_valid():
                request.session[HOME_PREVIEW_SESSION_KEY] = _serializar_home_preview(
                    form, request, config,
                )
                request.session.modified = True
                return redirect('sitio_web:panel_vista_previa_home')
            pestana_activa = _pestana_con_errores(form)
        elif 'guardar_sitio' in request.POST and form.is_valid():
            sitio = form.save(commit=False)
            if form.cleaned_data.get('quitar_home_fondo') and config.home_fondo_imagen:
                config.home_fondo_imagen.delete(save=False)
                sitio.home_fondo_imagen = None
            if form.cleaned_data.get('quitar_logo') and config.logo:
                config.logo.delete(save=False)
                sitio.logo = None
            if form.cleaned_data.get('quitar_favicon') and config.favicon:
                config.favicon.delete(save=False)
                sitio.favicon = None
            sitio.save()
            request.session.pop(HOME_PREVIEW_SESSION_KEY, None)
            messages.success(request, 'Configuración del sitio guardada.')
            return redirect(f'{reverse("sitio_web:panel_index")}?tab={pestana_activa}')
        elif 'guardar_sitio' in request.POST:
            pestana_activa = _pestana_con_errores(form)
    else:
        form = ConfiguracionSitioForm(instance=config, restringir_avanzado=restringir_avanzado)
        pestana_activa = request.GET.get('tab', 'inicio')
        if pestana_activa not in (*CAMPOS_PESTANA_SITIO.keys(), 'resenas', 'paginas'):
            pestana_activa = 'inicio'

    return render(request, 'sitio/panel/index.html', {
        'page_title': 'Sitio web',
        'page_subtitle': 'Contenido y políticas de la web pública',
        'form': form,
        'paginas': paginas,
        'resenas': Resena.objects.all(),
        'url_publica': '/',
        'resumen': _resumen_sitio(config, paginas),
        'pestana_activa': pestana_activa,
    })


def panel_vista_previa_home(request):
    preview = request.session.get(HOME_PREVIEW_SESSION_KEY)
    if not preview:
        messages.info(request, 'Configura el inicio y pulsa «Vista previa» para ver los cambios.')
        return redirect('sitio_web:panel_index')

    ctx = _contexto_home(request, sitio=_sitio_desde_preview(preview))
    ctx.update({
        'es_vista_previa': True,
        'url_panel_sitio': reverse('sitio_web:panel_index'),
    })
    return render(request, 'sitio/home.html', ctx)


def _volver_a_resenas():
    return redirect(f'{reverse("sitio_web:panel_index")}?tab=resenas')


def panel_resena(request, pk=None):
    resena = get_object_or_404(Resena, pk=pk) if pk else None
    form = ResenaForm(request.POST or None, instance=resena)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Reseña guardada.')
        return _volver_a_resenas()
    return render(request, 'sitio/panel/resena_form.html', {
        'page_title': 'Editar reseña' if resena else 'Nueva reseña',
        'form': form,
    })


def panel_resena_eliminar(request, pk):
    resena = get_object_or_404(Resena, pk=pk)
    if request.method == 'POST':
        resena.delete()
        messages.success(request, 'Reseña eliminada.')
        return _volver_a_resenas()
    return render(request, 'sitio/panel/resena_confirmar_eliminar.html', {
        'page_title': 'Eliminar reseña', 'resena': resena,
    })


def panel_pagina_crear(request):
    restringir_avanzado = not es_admin_sistema(request.user)
    if request.method == 'POST':
        form = PaginaInformativaForm(request.POST, restringir_avanzado=restringir_avanzado)
        if 'vista_previa_pagina' in request.POST:
            if form.is_valid():
                request.session[PAGINA_PREVIEW_SESSION_KEY] = _serializar_pagina_preview(form)
                request.session.modified = True
                return redirect('sitio_web:panel_vista_previa_pagina')
        elif 'guardar_pagina' in request.POST and form.is_valid():
            form.save()
            request.session.pop(PAGINA_PREVIEW_SESSION_KEY, None)
            messages.success(request, 'Página creada.')
            return redirect('sitio_web:panel_index')
    else:
        form = PaginaInformativaForm(restringir_avanzado=restringir_avanzado)

    return render(request, 'sitio/panel/pagina_form.html', {
        'page_title': 'Nueva página',
        'form': form,
        'accion': 'crear',
    })


def panel_pagina_editar(request, pk):
    pagina_obj = get_object_or_404(PaginaInformativa, pk=pk)
    restringir_avanzado = not es_admin_sistema(request.user)
    if request.method == 'POST':
        form = PaginaInformativaForm(request.POST, instance=pagina_obj, restringir_avanzado=restringir_avanzado)
        if 'vista_previa_pagina' in request.POST:
            if form.is_valid():
                request.session[PAGINA_PREVIEW_SESSION_KEY] = _serializar_pagina_preview(form, pk=pk)
                request.session.modified = True
                return redirect('sitio_web:panel_vista_previa_pagina')
        elif 'guardar_pagina' in request.POST and form.is_valid():
            form.save()
            request.session.pop(PAGINA_PREVIEW_SESSION_KEY, None)
            messages.success(request, 'Página actualizada.')
            return redirect('sitio_web:panel_index')
    else:
        form = PaginaInformativaForm(instance=pagina_obj, restringir_avanzado=restringir_avanzado)

    return render(request, 'sitio/panel/pagina_form.html', {
        'page_title': 'Editar página',
        'form': form,
        'accion': 'editar',
        'pagina': pagina_obj,
    })


def panel_vista_previa_pagina(request):
    preview = request.session.get(PAGINA_PREVIEW_SESSION_KEY)
    if not preview:
        messages.info(request, 'Edita la página y pulsa «Vista previa» para ver los cambios.')
        return redirect('sitio_web:panel_index')

    ctx = _contexto_publico(request)
    ctx.update({
        'pagina': _pagina_desde_preview(preview),
        'es_vista_previa': True,
        'url_panel_sitio': _url_panel_pagina_preview(preview),
    })
    return render(request, 'sitio/pagina.html', ctx)


@login_not_required
def robots_txt(request):
    lines = [
        'User-agent: *',
        'Allow: /',
        '',
        'Sitemap: https://robertrentacarrd.com/sitemap.xml',
    ]
    return HttpResponse('\n'.join(lines), content_type='text/plain')


@login_not_required
def clave_indexnow(request):
    return HttpResponse(CLAVE_INDEXNOW, content_type='text/plain')


@login_not_required
def cambiar_idioma(request, codigo):
    """Enlaces antiguos /idioma/en/: el idioma ahora va en la dirección."""
    with override(codigo if codigo in CODIGOS else IDIOMA_DEFECTO):
        return redirect('sitio:home', permanent=True)
