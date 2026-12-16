from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from .models import PaginaInformativa
from .services import tipos_publicos, vehiculos_publicos

# «contacto» va con las páginas traducidas.
PAGINAS_INFORMATIVAS = ('nosotros', 'servicios')


class SitemapMultilingue(Sitemap):
    """Cada dirección aparece en los 7 idiomas, enlazada con sus traducciones."""
    i18n = True
    alternates = True
    x_default = True


class SitioEstaticoSitemap(SitemapMultilingue):
    priority = 0.7
    changefreq = 'weekly'

    def items(self):
        items = [('home', {}), ('flota', {}), ('precios', {}), ('aeropuerto', {}), ('puerto_plata', {}), ('cibao', {}), ('privacidad', {})]
        items += [('tipo', {'slug': slug}) for slug in tipos_publicos().values_list('slug', flat=True)]
        if PaginaInformativa.objects.filter(slug='contacto', publicada=True).exists():
            items.append(('pagina', {'slug': 'contacto'}))
        return items

    def location(self, item):
        nombre, kwargs = item
        return reverse(f'sitio:{nombre}', kwargs=kwargs)


class PaginaSitemap(Sitemap):
    """Páginas escritas en el panel; solo en español."""
    priority = 0.5
    changefreq = 'monthly'

    def items(self):
        publicadas = set(
            PaginaInformativa.objects.filter(
                slug__in=PAGINAS_INFORMATIVAS, publicada=True,
            ).values_list('slug', flat=True)
        )
        return [slug for slug in PAGINAS_INFORMATIVAS if slug in publicadas]

    def location(self, item):
        return reverse('sitio:pagina', kwargs={'slug': item})


class VehiculoSitemap(SitemapMultilingue):
    priority = 0.9
    changefreq = 'weekly'

    def items(self):
        return vehiculos_publicos()

    def lastmod(self, obj):
        return obj.creado_en

    def location(self, obj):
        return obj.get_absolute_url()
