import io
import json
import re
from decimal import Decimal

from django.core.management import call_command
from django.test import TestCase, override_settings

from apps.configuracion.models import ConfiguracionEmpresa
from apps.vehiculos.models import CategoriaVehiculo, DireccionAnterior, Vehiculo

from .models import ConfiguracionSitio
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
        self.assertIn('<title>Rent a car en Santiago — Renta de carros', self.html('/'))
        self.assertIn('<title>Renta de autos en Santiago', self.html('/flota/'))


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
    def test_enlaces_llevan_la_direccion_y_el_mensaje_codificados(self):
        v = crear_vehiculo(marca='Kia & Co', modelo='Río', tarifa_diaria=Decimal('40.00'))
        html = self.client.get(v.get_absolute_url()).content.decode()
        url = f'http%3A%2F%2Ftestserver%2Fflota%2F{v.slug}%2F'
        self.assertIn(f'https://www.facebook.com/sharer/sharer.php?u={url}"', html)
        self.assertRegex(html, rf'https://wa\.me/\?text=Mira%20este%20Kia%20%26%20Co%20R%C3%ADo[^"]*40[^"]*{url}"')
        self.assertIn(f'data-url="http://testserver{v.get_absolute_url()}"', html)

    def test_en_ingles(self):
        v = crear_vehiculo()
        self.client.cookies['idioma'] = 'en'
        self.assertContains(self.client.get(v.get_absolute_url()), 'Copy link')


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
