import io
import shutil
import tempfile
from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import patch

from django.core.cache import cache
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.utils import timezone
from PIL import Image

from apps.sitio.models import ConfiguracionSitio
from apps.vehiculos.models import CategoriaVehiculo, Vehiculo, VehiculoFoto

from . import alojamiento
from .models import ArchivoAlojado
from .storage import generar_tamanos
from .templatetags.imagenes import url_imagen


def imagen(ancho=2000, alto=1000, formato='JPEG', modo='RGB'):
    buffer = io.BytesIO()
    Image.new(modo, (ancho, alto)).save(buffer, formato)
    return ContentFile(buffer.getvalue())


class AlojamientoStorageTests(TestCase):
    def setUp(self):
        media = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, media, ignore_errors=True)
        ajustes = override_settings(MEDIA_ROOT=media, ALOJAMIENTO_ACTIVO=True, ALOJAMIENTO_CLAVE='x')
        ajustes.enable()
        self.addCleanup(ajustes.disable)
        cache.clear()
        self.addCleanup(cache.clear)

        self.subidos = []
        for nombre, falso in (('subir', self._subir), ('eliminar', None)):
            parche = patch.object(alojamiento, nombre, side_effect=falso)
            setattr(self, nombre, parche.start())
            self.addCleanup(parche.stop)

    def _subir(self, contenido, nombre, carpeta=''):
        self.subidos.append(nombre)
        return {'id': len(self.subidos), 'url': f'https://cdn.test/{carpeta}/{nombre}'}

    def test_genera_tres_tamanos_sin_agrandar(self):
        def anchos(archivo):
            return {k: Image.open(io.BytesIO(v)).width for k, v in generar_tamanos(archivo).items()}

        self.assertEqual(anchos(imagen()), {'chica': 400, 'mediana': 800, 'grande': 1600})
        self.assertEqual(anchos(imagen(300, 200)), {'grande': 300})

    def test_conserva_transparencia(self):
        datos = generar_tamanos(imagen(500, 100, 'PNG', 'RGBA'))['grande']
        self.assertEqual(Image.open(io.BytesIO(datos)).mode, 'RGBA')

    def test_sube_y_entrega_cada_tamano(self):
        nombre = default_storage.save('vehiculos/galeria/kia.jpg', imagen())
        self.assertEqual(len(self.subidos), 3)
        self.assertIn('-chica.webp', default_storage.url(nombre, 'chica'))
        self.assertIn('-grande.webp', default_storage.url(nombre))

    def test_mismo_nombre_no_pisa_la_foto_anterior(self):
        uno = default_storage.save('vehiculos/galeria/image.jpg', imagen())
        dos = default_storage.save('vehiculos/galeria/image.jpg', imagen())
        self.assertNotEqual(uno, dos)

    def test_archivos_privados_no_salen_de_media(self):
        for ruta in ('reservas/devolucion/a.jpg', 'sitio/preview/1/logo.png'):
            nombre = default_storage.save(ruta, imagen(50, 50))
            self.assertTrue(default_storage.url(nombre).startswith('/media/'))
        self.assertEqual(self.subidos, [])

    def test_si_falla_a_mitad_queda_en_media_y_limpia(self):
        self.subir.side_effect = [{'id': 7, 'url': 'u'}, alojamiento.AlojamientoError('caído')]
        with self.assertLogs('apps.core.storage', 'ERROR'):
            nombre = default_storage.save('vehiculos/galeria/kia.jpg', imagen())
        self.eliminar.assert_called_once_with(7)
        self.assertTrue(default_storage.url(nombre).startswith('/media/'))
        with default_storage.open(nombre) as archivo:
            self.assertEqual(Image.open(archivo).width, 2000)

    def test_borrar_elimina_todos_los_tamanos(self):
        nombre = default_storage.save('vehiculos/galeria/kia.jpg', imagen())
        default_storage.delete(nombre)
        self.assertEqual(self.eliminar.call_count, 3)
        self.assertFalse(ArchivoAlojado.objects.exists())

    def test_filtro_con_enlace_externo(self):
        self.assertEqual(url_imagen(SimpleNamespace(url='https://x.test/a.jpg'), 'chica'), 'https://x.test/a.jpg')

    def test_migrar_imagenes_es_repetible(self):
        with override_settings(ALOJAMIENTO_ACTIVO=False):
            nombre = default_storage.save('sitio/logo/logo.png', imagen(900, 300, 'PNG'))
        config = ConfiguracionSitio.obtener()
        ConfiguracionSitio.objects.filter(pk=config.pk).update(logo=nombre)
        cache.clear()
        call_command('migrar_imagenes', simular=True, stdout=io.StringIO())
        self.assertEqual(self.subidos, [])
        for _ in range(2):
            call_command('migrar_imagenes', stdout=io.StringIO())
        self.assertEqual(len(self.subidos), 3)
        self.assertIn('cdn.test', default_storage.url(nombre))

    def _foto(self):
        vehiculo = Vehiculo.objects.create(
            marca='Kia', modelo='Rio', anio=2024, placa='A1', tarifa_diaria=1,
            categoria=CategoriaVehiculo.obtener_o_crear_default(),
        )
        foto = VehiculoFoto(vehiculo=vehiculo, orden=1)
        foto.imagen.save('kia.jpg', imagen())
        return foto

    def test_eliminar_foto_la_borra_del_alojamiento(self):
        foto = self._foto()
        with self.captureOnCommitCallbacks(execute=True):
            VehiculoFoto.objects.filter(pk=foto.pk).delete()
        self.assertEqual(sorted(c.args[0] for c in self.eliminar.call_args_list), [1, 2, 3])
        self.assertFalse(ArchivoAlojado.objects.exists())

    def test_eliminar_vehiculo_borra_sus_fotos(self):
        foto = self._foto()
        with self.captureOnCommitCallbacks(execute=True):
            foto.vehiculo.delete()
        self.assertEqual(self.eliminar.call_count, 3)

    def test_reemplazar_foto_borra_solo_la_anterior(self):
        foto = self._foto()
        with self.captureOnCommitCallbacks(execute=True):
            VehiculoFoto.objects.update_or_create(
                vehiculo=foto.vehiculo, orden=1,
                defaults={'imagen': SimpleUploadedFile('otra.jpg', imagen().read())},
            )
        self.assertEqual(sorted(c.args[0] for c in self.eliminar.call_args_list), [1, 2, 3])
        foto.refresh_from_db()
        self.assertEqual(ArchivoAlojado.objects.get().nombre, foto.imagen.name)

    def test_guardar_sin_cambiar_la_foto_no_borra(self):
        foto = self._foto()
        with self.captureOnCommitCallbacks(execute=True):
            foto.save()
            foto.vehiculo.save()
        self.eliminar.assert_not_called()

    def test_no_borra_una_imagen_que_usa_otro_registro(self):
        foto = self._foto()
        otra = VehiculoFoto.objects.create(vehiculo=foto.vehiculo, orden=2, imagen=foto.imagen.name)
        with self.captureOnCommitCallbacks(execute=True):
            otra.delete()
        self.eliminar.assert_not_called()

    def test_si_falla_el_borrado_se_puede_reintentar(self):
        foto = self._foto()
        self.eliminar.side_effect = alojamiento.AlojamientoError('caído')
        with self.assertLogs('apps.core.storage', 'ERROR'), self.captureOnCommitCallbacks(execute=True):
            foto.delete()
        self.assertTrue(ArchivoAlojado.objects.exists())
        self.eliminar.side_effect = None
        ArchivoAlojado.objects.update(creado_en=timezone.now() - timedelta(hours=2))
        call_command('limpiar_imagenes', stdout=io.StringIO())
        self.assertFalse(ArchivoAlojado.objects.exists())
