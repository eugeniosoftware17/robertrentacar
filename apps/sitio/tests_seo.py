import io
import json
import re
from decimal import Decimal
from unittest.mock import Mock, patch

from django.core.management import CommandError, call_command
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils.translation import activate

from apps.configuracion.models import ConfiguracionEmpresa
from apps.vehiculos.models import CategoriaVehiculo, DireccionAnterior, Vehiculo

from .i18n import TEXTOS
from .models import ConfiguracionSitio, PaginaInformativa, Resena
from .seo import CLAVE_INDEXNOW
from .tests import crear_vehiculo


@override_settings(DOMINIO_CANONICO='ejemplo.test', ALLOWED_HOSTS=['ejemplo.test', 'localhost'])
class DominioCanonicoTests(TestCase):
    def pedir(self, host, secure=False, path='/flota/?categoria=suv', metodo='get'):
        return getattr(self.client, metodo)(path, headers={'host': host}, secure=secure)

    def test_http_y_www_van_a_https_sin_www(self):
        for host, secure in (('ejemplo.test', False), ('www.ejemplo.test', False), ('www.ejemplo.test', True)):
            r = self.pedir(host, secure)
            self.assertEqual((r.status_code, r['Location']), (301, 'https://ejemplo.test/flota/?categoria=suv'))

    def test_no_redirige_el_destino_final_ni_localhost(self):
        self.assertEqual(self.pedir('ejemplo.test', True).status_code, 200)
        self.assertEqual(self.pedir('localhost').status_code, 200)

    def test_post_conserva_el_metodo(self):
        self.assertEqual(self.pedir('ejemplo.test', metodo='post').status_code, 308)

    def test_no_interfiere_con_la_validacion_ssl(self):
        self.assertEqual(self.pedir('ejemplo.test', path='/.well-known/acme-challenge/x').status_code, 404)


@override_settings(DOMINIO_CANONICO='ejemplo.test')
class IndexNowTests(TestCase):
    def avisar(self, clave=CLAVE_INDEXNOW, estado=202):
        mapa = '<loc>https://ejemplo.test/</loc><loc>https://ejemplo.test/flota/</loc>'
        with patch('apps.sitio.management.commands.avisar_buscadores.requests.get') as get, \
                patch('apps.sitio.management.commands.avisar_buscadores.requests.post') as post:
            get.side_effect = [Mock(status_code=200, text=clave), Mock(status_code=200, text=mapa)]
            post.return_value = Mock(status_code=estado, text='')
            try:
                call_command('avisar_buscadores', stdout=io.StringIO())
            finally:
                self.post = post

    def test_la_clave_es_publica(self):
        r = self.client.get(f'/{CLAVE_INDEXNOW}.txt')
        self.assertEqual((r.status_code, r.content.decode()), (200, CLAVE_INDEXNOW))

    def test_verificacion_de_bing_en_el_inicio(self):
        self.assertContains(self.client.get('/'), '<meta name="msvalidate.01" content="8E5E788417E32F1C581C628120EE0C27" />')

    def test_envia_las_direcciones_del_sitemap(self):
        self.avisar()
        self.assertEqual(
            self.post.call_args.kwargs['json']['urlList'], ['https://ejemplo.test/', 'https://ejemplo.test/flota/'],
        )

    def test_no_envia_si_la_clave_no_esta_publicada(self):
        with self.assertRaises(CommandError):
            self.avisar(clave='otra')
        self.post.assert_not_called()

    def test_informa_si_el_buscador_rechaza(self):
        with self.assertRaises(CommandError):
            self.avisar(estado=403)


class MetadatosTests(TestCase):
    def setUp(self):
        self.categoria = CategoriaVehiculo.objects.create(nombre='Sedán', slug='sedan')
        self.vehiculo = crear_vehiculo(
            categoria=self.categoria, tarifa_diaria=Decimal('1240.50'), foto_url='https://x.test/a.jpg',
        )
        empresa = ConfiguracionEmpresa.obtener()
        empresa.ciudad = 'Santiago'
        empresa.save()

    def html(self, url):
        return self.client.get(url).content.decode()

    def test_filtros_apuntan_a_la_flota(self):
        html = self.html('/flota/?categoria=sedan&transmision=manual')
        self.assertIn('<link rel="canonical" href="http://testserver/flota/" />', html)

    def test_categoria_inexistente_lleva_a_toda_la_flota(self):
        self.assertRedirects(self.client.get('/flota/?categoria=no-existe'), '/flota/')
        self.assertRedirects(
            self.client.get('/flota/?categoria=no-existe&transmision=manual'), '/flota/?transmision=manual',
        )

    def test_categoria_escrita_a_la_antigua_se_normaliza(self):
        self.assertRedirects(self.client.get('/flota/', {'categoria': 'Sedán'}), '/flota/?categoria=sedan')
        self.assertEqual(self.client.get('/flota/?categoria=sedan').status_code, 200)

    def test_ficha_con_precio_moneda_e_imagen_validos(self):
        html = self.html(self.vehiculo.get_absolute_url())
        datos = json.loads(re.search(r'(?s)<script type="application/ld\+json">(.*?)</script>', html)[1])
        self.assertEqual(datos['offers']['price'], '1240.50')
        self.assertEqual(datos['offers']['priceCurrency'], 'USD')
        self.assertEqual(datos['image'], ['https://x.test/a.jpg'])
        self.assertNotIn('cat_', html.split('</head>')[0])
        self.assertIn('Sedán', datos['description'])

    def test_datos_estructurados_no_cierran_el_script(self):
        Vehiculo.objects.filter(pk=self.vehiculo.pk).update(marca='</script><b>')
        html = self.html(self.vehiculo.get_absolute_url())
        bloque = html.split('application/ld+json">')[1].split('</script>')[0]
        self.assertEqual(json.loads(bloque)['brand']['name'], '</script><b>')

    def test_descripcion_larga_no_corta_palabras(self):
        Vehiculo.objects.filter(pk=self.vehiculo.pk).update(descripcion_web='comodidad ' * 40)
        meta = re.search(r'<meta name="description" content="([^"]*)"', self.html(self.vehiculo.get_absolute_url()))[1]
        self.assertLessEqual(len(meta), 160)
        self.assertTrue(meta.endswith('comodidad…'))

    def test_titulos_con_lo_que_busca_la_gente(self):
        self.assertIn('<title>Rent a car en Santiago, República Dominicana', self.html('/'))
        self.assertIn('<title>Renta de autos en Santiago', self.html('/flota/'))

    def test_cada_pagina_se_puede_compartir_y_lleva_los_datos_del_negocio(self):
        Vehiculo.objects.filter(pk=self.vehiculo.pk).update(foto_url='', visible_en_web=True)
        for url in ('/', '/flota/', f'/renta/{self.categoria.slug}/', '/precios-rent-car-santiago/', self.vehiculo.get_absolute_url()):
            html = self.html(url)
            self.assertRegex(html, r'og:image" content="http://testserver/static/sitio/compartir[^"]*\.jpg"', url)
            self.assertEqual(html.count('"AutoRental"'), 1, url)
            self.assertEqual(html.count('<h1'), 1, url)
            self.assertIn("object-src 'none'", self.client.get(url)['Content-Security-Policy'])
            for img in re.findall('<img[^>]*>', html):
                self.assertIn('width=', img)

    def test_dos_vehiculos_iguales_no_repiten_el_titulo(self):
        def titulo(v):
            return re.search('<title>(.*?)</title>', self.html(v.get_absolute_url()))[1]

        datos = {'visible_en_web': True, 'categoria': self.categoria, 'marca': 'Honda', 'modelo': 'CR-V', 'anio': 2021}
        uno = crear_vehiculo(**datos, color='Blanco', placa='TIT-1')
        dos = crear_vehiculo(**datos, color='Negro', placa='TIT-2')
        self.assertIn('Honda CR-V 2021 Blanco en Santiago', titulo(uno))
        Vehiculo.objects.filter(pk=dos.pk).update(color='blanco')
        self.assertNotEqual(titulo(uno), titulo(dos))
        self.assertNotIn('VEH-', titulo(self.vehiculo))


class DireccionAnteriorTests(TestCase):
    def test_corregir_el_nombre_cambia_la_direccion_y_redirige_la_vieja(self):
        v = crear_vehiculo(marca='JEEP HONDA', modelo='CR-V', anio=2021)
        for marca in ('Honda', 'Honda Motor'):
            v.marca = marca
            v.save()
        for vieja in ('jeep-honda-cr-v-2021', 'honda-cr-v-2021'):
            self.assertRedirects(
                self.client.get(f'/flota/{vieja}/'), '/flota/honda-motor-cr-v-2021/', status_code=301,
            )

    def test_volver_al_nombre_anterior_no_crea_bucle(self):
        v = crear_vehiculo()
        original = v.slug
        for marca in ('Otra', 'Toyota'):
            v.marca = marca
            v.save()
        self.assertEqual(v.slug, original)
        self.assertEqual(self.client.get(f'/flota/{original}/').status_code, 200)
        self.assertFalse(DireccionAnterior.objects.filter(slug=original).exists())

    def test_guardar_sin_cambiar_el_nombre_conserva_la_direccion(self):
        uno, dos = crear_vehiculo('A1'), crear_vehiculo('A2')
        dos.color = 'Rojo'
        dos.save()
        self.assertEqual(dos.slug, f'{uno.slug}-2')
        self.assertFalse(DireccionAnterior.objects.exists())

    def test_comando_actualiza_direcciones_viejas(self):
        v = crear_vehiculo(modelo='Yaris', anio=2020, slug='toyota-raris-2020')
        call_command('actualizar_direcciones', simular=True, stdout=io.StringIO())
        v.refresh_from_db()
        self.assertEqual(v.slug, 'toyota-raris-2020')
        call_command('actualizar_direcciones', stdout=io.StringIO())
        self.assertRedirects(self.client.get('/flota/toyota-raris-2020/'), '/flota/toyota-yaris-2020/', status_code=301)

    def test_direccion_desconocida_da_404(self):
        self.assertEqual(self.client.get('/flota/no-existe/').status_code, 404)


class RecomendacionesTests(TestCase):
    def setUp(self):
        self.suv = CategoriaVehiculo.objects.get_or_create(slug='suv', defaults={'nombre': 'SUV'})[0]
        self.van = CategoriaVehiculo.objects.get_or_create(slug='van', defaults={'nombre': 'Van'})[0]
        self.rav4 = crear_vehiculo('A1', modelo='RAV4', categoria=self.suv)
        self.yaris = crear_vehiculo('A2', modelo='Yaris', categoria=self.suv)

    def test_filtro_sin_resultados_recomienda_los_demas(self):
        r = self.client.get('/flota/?categoria=van')
        self.assertEqual(list(r.context['vehiculos']), [])
        self.assertCountEqual(r.context['recomendados'], [self.rav4, self.yaris])
        self.assertContains(r, 'También te puede interesar')

    def test_recomendados_no_repite_los_resultados(self):
        hiace = crear_vehiculo('A3', modelo='Hiace', categoria=self.van)
        r = self.client.get('/flota/?categoria=van')
        self.assertEqual(list(r.context['vehiculos']), [hiace])
        self.assertCountEqual(r.context['recomendados'], [self.rav4, self.yaris])

    def test_sin_filtros_no_hay_recomendados(self):
        self.assertNotContains(self.client.get('/flota/'), 'También te puede interesar')

    def test_vehiculo_oculto_o_borrado_da_404_con_recomendaciones(self):
        oculto = crear_vehiculo('A4', modelo='Hilux', categoria=self.van, visible_en_web=False)
        hiace = crear_vehiculo('A5', modelo='Hiace', categoria=self.van)
        r = self.client.get(oculto.get_absolute_url())
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.context['recomendados'][0], hiace)
        self.assertContains(self.client.get('/flota/no-existe/'), 'RAV4', status_code=404)


class CompartirTests(TestCase):
    def tearDown(self):
        activate('es')  # las páginas en otro idioma lo dejan activo

    def test_enlaces_llevan_la_direccion_y_el_mensaje_codificados(self):
        v = crear_vehiculo(marca='Kia & Co', modelo='Río', tarifa_diaria=Decimal('40.00'))
        html = self.client.get(v.get_absolute_url()).content.decode()
        url = f'http%3A%2F%2Ftestserver%2Fflota%2F{v.slug}%2F'
        self.assertIn(f'https://www.facebook.com/sharer/sharer.php?u={url}"', html)
        self.assertRegex(html, rf'https://wa\.me/\?text=Mira%20este%20Kia%20%26%20Co%20R%C3%ADo[^"]*40[^"]*{url}"')
        self.assertIn(f'data-url="http://testserver{v.get_absolute_url()}"', html)

    def test_en_ingles(self):
        v = crear_vehiculo()
        self.assertContains(self.client.get('/en' + v.get_absolute_url()), 'Copy link')


class RotacionTests(TestCase):
    def setUp(self):
        self.sin_foto = crear_vehiculo('S1', modelo='AAA', destacado_web=True)
        for n in range(10):
            crear_vehiculo(f'F{n}', modelo=f'M{n}', foto_url='https://x.test/a.jpg', destacado_web=n < 5)

    def ordenes(self, url, clave, veces=12):
        return [[v.pk for v in self.client.get(url).context[clave]] for _ in range(veces)]

    def test_la_flota_cambia_de_orden_con_los_sin_foto_al_final(self):
        ordenes = self.ordenes('/flota/', 'vehiculos')
        self.assertGreater(len({tuple(o) for o in ordenes}), 1)
        for orden in ordenes:
            self.assertEqual(len(set(orden)), 11)
            self.assertEqual(orden[-1], self.sin_foto.pk)

    def test_el_inicio_mezcla_destacados_y_rota_toda_la_flota(self):
        ConfiguracionSitio.objects.filter(pk=ConfiguracionSitio.obtener().pk).update(home_destacados_cantidad=4)
        destacados = set(Vehiculo.objects.filter(destacado_web=True).values_list('pk', flat=True))
        vistos = set()
        for orden in self.ordenes('/', 'destacados', 60):
            self.assertEqual(len(set(orden)), 4)
            self.assertGreaterEqual(len(destacados & set(orden)), 2)
            vistos |= set(orden)
        self.assertEqual(len(vistos), 10)
        self.assertNotIn(self.sin_foto.pk, vistos)


class IdiomasTests(TestCase):
    def tearDown(self):
        activate('es')  # las páginas en otro idioma lo dejan activo

    OTROS = ('en', 'fr', 'pt', 'de', 'it', 'ru')

    def setUp(self):
        self.categoria, _ = CategoriaVehiculo.objects.get_or_create(slug='suv', defaults={'nombre': 'SUV'})
        self.v = crear_vehiculo(categoria=self.categoria, color='BLANCA', descripcion_web='Texto en español')
        self.rutas = [
            '/', '/flota/', '/renta/suv/', '/rent-a-car-aeropuerto-cibao-santiago/', '/rent-a-car-puerto-plata/', '/rent-a-car-cibao/', '/precios-rent-car-santiago/', '/politica-de-privacidad/',
            f'/flota/{self.v.slug}/', f'/reservar/{self.v.slug}/',
        ]

    def test_todos_los_textos_estan_en_los_7_idiomas_con_los_mismos_datos(self):
        for clave, textos in TEXTOS.items():
            if clave == 'nav_ir_panel':
                continue
            self.assertEqual(set(textos), {'es', *self.OTROS}, clave)
            datos = {idioma: sorted(re.findall(r'{\w+}', t)) for idioma, t in textos.items()}
            for idioma in self.OTROS:
                self.assertEqual(datos[idioma], datos['es'], (clave, idioma))

    def test_cada_pagina_abre_en_cada_idioma_sin_mezclar_enlaces(self):
        for idioma in self.OTROS:
            for ruta in self.rutas:
                r = self.client.get(f'/{idioma}{ruta}')
                self.assertEqual(r.status_code, 200, (idioma, ruta))
                html = r.content.decode()
                self.assertIn(f'<html lang="{idioma}">', html)
                self.assertNotRegex(html, r'{\w+}(?!")[^"]*</(?:p|h1|h2|title)>')
                principal = re.search(r'(?s)<main.*</main>', html)[0]
                for enlace in re.findall(r'href="(/[^"]*)"', principal):
                    self.assertTrue(enlace.startswith(f'/{idioma}/'), (idioma, ruta, enlace))

    def test_hreflang_enlaza_todas_las_versiones(self):
        for ruta in ('/flota/', '/fr/flota/'):
            html = self.client.get(ruta).content.decode()
            versiones = dict(re.findall(r'hreflang="([\w-]+)" href="http://testserver([^"]+)"', html))
            self.assertEqual(versiones, {
                'es': '/flota/', 'x-default': '/flota/', **{i: f'/{i}/flota/' for i in self.OTROS},
            })
            self.assertIn(f'rel="canonical" href="http://testserver{ruta}"', html)

    def test_descripcion_y_color_en_el_idioma(self):
        html = self.client.get(f'/fr/flota/{self.v.slug}/').content.decode()
        self.assertNotIn('Texto en español', html)
        self.assertIn('Disponible à la location', html)
        self.assertIn('Blanc<', html)

    def test_el_panel_no_tiene_prefijo_de_idioma(self):
        self.assertEqual(self.client.get('/en/dv-rc-ops/').status_code, 404)

    def test_filtro_de_categoria_apunta_a_su_pagina(self):
        html = self.client.get('/flota/?categoria=suv').content.decode()
        self.assertIn('rel="canonical" href="http://testserver/renta/suv/"', html)
        self.assertNotIn('hreflang="x-default"', html)

    def test_tipo_sin_vehiculos_lleva_a_la_flota(self):
        self.assertRedirects(self.client.get('/fr/renta/van/'), '/fr/flota/')

    def test_sitemap_incluye_las_traducciones(self):
        xml = self.client.get('/sitemap.xml').content.decode()
        for ruta in ('/', '/renta/suv/', '/rent-a-car-aeropuerto-cibao-santiago/', '/rent-a-car-puerto-plata/', '/rent-a-car-cibao/', '/precios-rent-car-santiago/', '/politica-de-privacidad/', f'/flota/{self.v.slug}/'):
            for prefijo in ('', *(f'/{i}' for i in self.OTROS)):
                self.assertIn(f'{prefijo}{ruta}</loc>', xml)

    def test_precios_salen_de_las_tarifas(self):
        Vehiculo.objects.filter(pk=self.v.pk).update(tarifa_diaria=Decimal('40'))
        crear_vehiculo('CARO1', categoria=self.categoria, modelo='Caro', tarifa_diaria=Decimal('90'))
        crear_vehiculo('OCULTO1', categoria=self.categoria, modelo='Oculto', tarifa_diaria=Decimal('10'), visible_en_web=False)
        r = self.client.get('/precios-rent-car-santiago/')
        self.assertContains(r, 'Desde USD$ 40</td><td>USD$ 280</td><td>USD$ 1200</td>')
        self.assertContains(r, 'USD$ 90</td><td>USD$ 630</td><td>USD$ 2700</td>')
        self.assertNotContains(r, 'Oculto')
        self.assertEqual(r.context['mas_barato'], self.v)

    def test_formas_de_buscar_estan_en_las_paginas(self):
        for ruta, frases in {
            '/': ('rent a car en', 'rent car en santiago', 'renta car', 'alquiler de coches', 'renta de vehículos'),
            '/flota/': ('renta de autos', 'renta de carros', 'alquiler de vehículos'),
            '/rent-a-car-aeropuerto-cibao-santiago/': ('rent car en el aeropuerto de santiago',),
            '/renta/suv/': ('alquiler de jeepeta en santiago',),
            '/en/': ('car rental', 'rent a car', 'car hire'),
        }.items():
            html = self.client.get(ruta).content.decode().lower()
            for frase in frases:
                self.assertIn(frase, html, ruta)

    def test_errores_de_reserva_traducidos(self):
        r = self.client.post(f'/de/reservar/{self.v.slug}/', {
            'vehiculo': self.v.pk, 'fecha_inicio': '2099-01-10', 'fecha_fin': '2099-01-05',
        })
        self.assertContains(r, 'Das Enddatum muss nach dem Beginn liegen.')

    def test_datos_del_negocio(self):
        ConfiguracionEmpresa.objects.update_or_create(pk=ConfiguracionEmpresa.obtener().pk, defaults={'ciudad': 'Santiago'})
        html = self.client.get('/').content.decode()
        datos = json.loads(re.search(r'ld\+json">(.*?)</script>', html)[1])
        self.assertEqual(datos['@type'], ['AutoRental', 'LocalBusiness'])
        self.assertIn('STI', [a.get('iataCode') for a in datos['areaServed']])

    def test_contacto_traducido(self):
        PaginaInformativa.objects.create(slug='contacto', titulo='Contacto', contenido='<p>Texto panel</p>')
        r = self.client.get('/ru/pagina/contacto/')
        self.assertContains(r, '<h1>Контакты</h1>')
        self.assertNotContains(r, 'Texto panel')

    def test_privacidad_enlazada_en_el_pie_y_en_la_reserva(self):
        Vehiculo.objects.update(visible_en_web=False)
        self.assertContains(self.client.get('/politica-de-privacidad/'), '<h2>Tus derechos</h2>')  # abre sin flota
        Vehiculo.objects.update(visible_en_web=True)
        self.assertContains(self.client.get('/'), 'href="/politica-de-privacidad/"', count=1)
        self.assertContains(self.client.get(f'/en/reservar/{self.v.slug}/'), 'href="/en/politica-de-privacidad/"', count=2)


class ResenasTests(TestCase):
    """La migración 0019 ya dejó cargadas las 15 de Google."""

    def mostrar(self, valor):
        ConfiguracionSitio.obtener()
        ConfiguracionSitio.objects.update(mostrar_resenas=valor)

    def test_la_portada_muestra_las_visibles_con_texto_primero(self):
        self.mostrar(True)
        r = self.client.get('/')
        self.assertEqual((Resena.objects.count(), len(r.context['resenas'])), (15, 15))
        self.assertEqual([bool(x.texto) for x in r.context['resenas']], [True] * 8 + [False] * 7)
        self.assertContains(r, 'Excelente servicio muy amable y los mejores precios')
        self.assertContains(r, 'Mi papa muy bueno')
        self.assertContains(r, 'src="https://lh3.googleusercontent.com/a-/', count=7)
        self.assertContains(r, 'href="https://www.google.com/maps/contrib/', count=15)

    def test_se_apagan_con_la_casilla_del_panel(self):
        self.mostrar(False)
        self.assertNotContains(self.client.get('/'), 'sitio-resenas')

    def test_el_texto_no_puede_inyectar_html(self):
        self.mostrar(True)
        Resena.objects.create(nombre='X', fecha='2026-01-01', texto='<script>alert(1)</script>')
        self.assertNotContains(self.client.get('/'), '<script>alert(1)')

    def test_panel_crea_edita_y_elimina(self):
        self.client.force_login(get_user_model().objects.create_superuser('admin', 'a@x.test', 'x'))
        datos = {'nombre': 'Ana', 'estrellas': 4, 'fecha': '2026-12-01', 'texto': 'Bien', 'visible': 'on'}
        crear = reverse('sitio_web:panel_resena_crear')
        self.assertContains(self.client.post(crear, {**datos, 'estrellas': 6}), 'mod-error')
        self.assertContains(self.client.post(crear, datos, follow=True), 'Reseña guardada.')
        ana = Resena.objects.get(nombre='Ana')
        editar = reverse('sitio_web:panel_resena_editar', args=[ana.pk])
        self.assertContains(self.client.get(editar), 'value="2026-12-01"')
        self.client.post(editar, {**datos, 'visible': ''})
        ana.refresh_from_db()
        self.assertFalse(ana.visible)
        eliminar = reverse('sitio_web:panel_resena_eliminar', args=[ana.pk])
        self.client.get(eliminar)
        self.assertTrue(Resena.objects.filter(pk=ana.pk).exists())
        self.client.post(eliminar)
        self.assertFalse(Resena.objects.filter(pk=ana.pk).exists())

    def test_el_panel_exige_iniciar_sesion(self):
        self.assertEqual(self.client.get(reverse('sitio_web:panel_resena_crear')).status_code, 302)
