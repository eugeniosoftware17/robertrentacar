from datetime import timedelta
from unittest.mock import patch
from urllib.parse import unquote

from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.core.permisos import GRUPO_EMPLEADO
from apps.core.sync_permisos import sincronizar_permisos_grupos
from apps.reservas.models import Reserva
from apps.reservas.tests import crear_cliente, crear_vehiculo

from .models import CorreoBaja, CorreoEnviado
from .services import MAX_POR_ENVIO, url_baja


@override_settings(DOMINIO_CANONICO='ejemplo.test', DEFAULT_FROM_EMAIL='info@ejemplo.test')
class CorreosTests(TestCase):
    def setUp(self):
        self.admin = get_user_model().objects.create_superuser('admin', 'a@x.test', 'x')
        self.client.force_login(self.admin)
        self.url = reverse('correos:nuevo')
        hoy = timezone.localdate()
        self.cliente = crear_cliente()
        self.cliente.email = 'Juan@x.test'
        self.cliente.save()
        self.reserva = Reserva.objects.create(
            cliente=self.cliente, vehiculo=crear_vehiculo(), estado=Reserva.Estado.COMPLETADA,
            fecha_inicio=hoy - timedelta(days=3), fecha_fin=hoy - timedelta(days=1),
        )

    def enviar(self, **datos):
        return self.client.post(self.url, {
            'plantilla': 'invitacion', 'idioma': 'es', 'asunto': 'Hola, {nombre}',
            'mensaje': 'Hola, {nombre}:\n\nTexto', **datos,
        }, follow=True)

    def test_envia_por_separado_y_guarda_el_historial(self):
        r = self.enviar(otros='Ana López <ana@x.test>\nluis@x.test; ANA@x.test')
        self.assertContains(r, '2 correos enviados')
        self.assertEqual([m.to for m in mail.outbox], [['ana@x.test'], ['luis@x.test']])
        self.assertEqual([m.subject for m in mail.outbox], ['Hola, Ana', 'Hola'])
        self.assertTrue(mail.outbox[1].body.startswith('Hola:'))
        self.assertIn('https://ejemplo.test/flota/', mail.outbox[0].body)
        self.assertIn('https://ejemplo.test/correo/baja/', mail.outbox[0].extra_headers['List-Unsubscribe'])
        self.assertEqual(CorreoEnviado.objects.filter(estado='enviado', enviado_por=self.admin).count(), 2)
        detalle = reverse('correos:ver', args=[CorreoEnviado.objects.first().pk])
        self.assertContains(self.client.get(detalle), 'Texto')

    def test_resena_solo_a_quien_ya_rento(self):
        self.assertContains(self.enviar(plantilla='resena', otros='ana@x.test'), 'Google solo acepta')
        Reserva.objects.update(estado=Reserva.Estado.PENDIENTE)
        r = self.enviar(plantilla='resena', clientes=[self.cliente.pk])
        self.assertContains(r, 'no tiene una renta completada')
        self.assertEqual(mail.outbox, [])

        Reserva.objects.update(estado=Reserva.Estado.COMPLETADA)
        self.enviar(plantilla='resena', clientes=[self.cliente.pk])
        self.assertIn('https://share.google/', mail.outbox[0].body)
        self.reserva.refresh_from_db()
        self.assertIsNotNone(self.reserva.resena_pedida_en)

    def test_quien_no_fue_atendido_no_recibe_el_enlace_de_google(self):
        self.enviar(plantilla='no_atendido', otros='ana@x.test')
        self.assertNotIn('share.google', mail.outbox[0].body)

    def test_no_repite_ni_escribe_a_quien_se_dio_de_baja(self):
        self.enviar(otros='ana@x.test')
        self.assertContains(self.enviar(otros='ana@x.test'), 'ya lo recibió')
        self.assertEqual(len(mail.outbox), 1)
        self.enviar(otros='ana@x.test', repetir='on')
        self.assertEqual(len(mail.outbox), 2)

        ruta = url_baja('ana@x.test').removeprefix('https://ejemplo.test')
        self.client.logout()
        self.assertContains(self.client.get(ruta), 'ana@x.test')
        self.assertFalse(CorreoBaja.objects.exists())
        self.assertContains(self.client.post(ruta), 'Listo')
        self.assertEqual(self.client.post('/correo/baja/inventado/').status_code, 404)
        self.client.force_login(self.admin)
        self.assertContains(self.enviar(otros='ana@x.test', repetir='on'), 'pidió no recibir')
        self.assertEqual(len(mail.outbox), 2)

    def test_valida_destinatarios_y_limites(self):
        self.assertContains(self.enviar(), 'Elige al menos un cliente')
        self.assertContains(self.enviar(otros='esto no es'), 'no es válido')
        muchos = '\n'.join(f'p{i}@x.test' for i in range(MAX_POR_ENVIO + 1))
        self.assertContains(self.enviar(otros=muchos), f'máximo {MAX_POR_ENVIO}')
        with patch('apps.correos.forms.MAX_POR_DIA', 0):
            self.assertContains(self.enviar(otros='ana@x.test'), 'Se pasa del límite')
        self.assertEqual(mail.outbox, [])

    def test_un_fallo_queda_en_el_historial_y_sigue_con_los_demas(self):
        original = mail.EmailMultiAlternatives.send

        def falla(correo, *args, **kwargs):
            if correo.to == ['mal@x.test']:
                raise OSError('rechazado')
            return original(correo, *args, **kwargs)

        with patch('django.core.mail.EmailMultiAlternatives.send', falla), self.assertLogs('apps.correos', 'ERROR'):
            self.enviar(otros='mal@x.test\nana@x.test')
        self.assertEqual(
            dict(CorreoEnviado.objects.values_list('email', 'estado')),
            {'mal@x.test': 'error', 'ana@x.test': 'enviado'},
        )

    def test_sin_conexion_no_se_pierde_lo_escrito(self):
        with patch('django.core.mail.backends.locmem.EmailBackend.open', side_effect=OSError), \
                self.assertLogs('apps.correos', 'ERROR'):
            r = self.enviar(otros='ana@x.test', asunto='Mi asunto')
        self.assertContains(r, 'No se envió nada')
        self.assertContains(r, 'Mi asunto')

    @override_settings(DEFAULT_FROM_EMAIL='')
    def test_avisa_si_falta_configurar_el_correo(self):
        self.assertContains(self.enviar(otros='ana@x.test'), 'EMAIL_HOST_USER')
        self.assertFalse(CorreoEnviado.objects.exists())

    def test_el_mensaje_no_mete_html(self):
        r = self.client.post(reverse('correos:vista_previa'), {
            'plantilla': 'libre', 'idioma': 'es', 'asunto': 'x', 'mensaje': '<script>alert(1)</script>',
        })
        self.assertContains(r, '&lt;script&gt;')
        self.assertNotContains(r, '<script>')

    def test_resena_por_whatsapp_a_un_cliente_anterior(self):
        url = reverse('correos:resena_whatsapp')
        r = self.client.post(url, {'nombre': 'ana lópez', 'telefono': '829-555-0000', 'idioma': 'es'})
        self.assertTrue(r['Location'].startswith('https://wa.me/18295550000?text='))
        self.assertIn('¡Hola, Ana! Gracias por rentar con', unquote(r['Location']))
        r = self.client.post(url, {'nombre': 'Ana', 'telefono': '1', 'idioma': 'es'})
        self.assertRedirects(r, reverse('correos:lista'))

    def test_empleado_no_entra_sin_permiso(self):
        sincronizar_permisos_grupos()
        empleado = get_user_model().objects.create_user('empleado', password='x')
        empleado.groups.add(empleado.groups.model.objects.get(name=GRUPO_EMPLEADO))
        self.client.force_login(empleado)
        self.assertEqual(self.client.get(self.url).status_code, 403)
