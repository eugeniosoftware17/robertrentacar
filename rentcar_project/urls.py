from django.contrib import admin
from django.contrib.auth.decorators import login_not_required
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path, re_path
from django.conf import settings
from django.conf.urls.i18n import i18n_patterns
from django.views.static import serve

from apps.core import views as core_views
from apps.correos import views as correos_views
from apps.sitio.sitemaps import PaginaSitemap, SitioEstaticoSitemap, VehiculoSitemap

_panel = settings.PANEL_PATH.strip('/') + '/'

sitemaps = {
    'static': SitioEstaticoSitemap,
    'paginas': PaginaSitemap,
    'vehiculos': VehiculoSitemap,
}

urlpatterns = [
    path('admin/', admin.site.urls),
    path('sitemap.xml', login_not_required(sitemap), {'sitemaps': sitemaps}, name='sitemap'),
    path('correo/baja/<str:token>/', correos_views.baja, name='correo_baja'),
    path('', include('apps.cuentas.urls')),
    path(_panel, include([
        path('', core_views.dashboard, name='dashboard'),
        path('buscar/', core_views.buscar_global, name='buscar_global'),
        path('vehiculos/', include('apps.vehiculos.urls')),
        path('clientes/', include('apps.clientes.urls')),
        path('reservas/', include('apps.reservas.urls')),
        path('calendario/', include('apps.calendario.urls')),
        path('mantenimiento/', include('apps.mantenimiento.urls')),
        path('pagos/', include('apps.pagos.urls')),
        path('reportes/', include('apps.reportes.urls')),
        path('finanzas/', include('apps.finanzas.urls')),
        path('configuracion/', include('apps.configuracion.urls')),
        path('sitio/', include('apps.sitio.panel_urls')),
        path('correos/', include('apps.correos.urls')),
    ])),
]

# Sitio público: español en la raíz y los demás idiomas con prefijo (/en/, /fr/...).
urlpatterns += i18n_patterns(
    path('', include('apps.sitio.urls')),
    prefix_default_language=False,
)

urlpatterns += [
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
]
