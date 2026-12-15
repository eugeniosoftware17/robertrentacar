"""Avisa a Bing, Yandex y los demás buscadores de IndexNow de las páginas del sitio.

Se ejecuta en el servidor después de publicar cambios: python manage.py avisar_buscadores
Google no usa IndexNow: allí se pide desde Search Console.
"""
import re
from html import unescape

import requests
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from apps.sitio.seo import CLAVE_INDEXNOW


class Command(BaseCommand):
    help = 'Envía las direcciones del sitemap a los buscadores que usan IndexNow.'

    def handle(self, *args, **options):
        base = f'https://{settings.DOMINIO_CANONICO}'
        clave_url = f'{base}/{CLAVE_INDEXNOW}.txt'
        try:
            clave = requests.get(clave_url, timeout=30)
            if clave.status_code != 200 or clave.text.strip() != CLAVE_INDEXNOW:
                raise CommandError(f'{clave_url} todavía no responde: publica los cambios y reinicia la app.')
            mapa = requests.get(f'{base}/sitemap.xml', timeout=60)
            mapa.raise_for_status()
            urls = [unescape(u) for u in re.findall(r'<loc>(.*?)</loc>', mapa.text)]
            if not urls:
                raise CommandError('El sitemap no tiene direcciones.')
            r = requests.post('https://api.indexnow.org/indexnow', timeout=60, json={
                'host': settings.DOMINIO_CANONICO, 'key': CLAVE_INDEXNOW, 'keyLocation': clave_url, 'urlList': urls,
            })
        except requests.RequestException as e:
            raise CommandError(f'No se pudo conectar: {e}')
        if r.status_code not in (200, 202):
            raise CommandError(f'IndexNow respondió {r.status_code}: {r.text[:300]}')
        self.stdout.write(self.style.SUCCESS(f'{len(urls)} páginas enviadas (respuesta {r.status_code}).'))
