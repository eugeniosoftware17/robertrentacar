import sys
from pathlib import Path

from decouple import Csv, config
from django.utils.csp import CSP

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = config('SECRET_KEY', default='django-insecure-(n(f5@g^w7_$&f!!uu&3dzr^&qpf39vbj36=vq(5kwv@d2z3q=')
DEBUG = config('DEBUG', default=False, cast=bool)
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='127.0.0.1,localhost', cast=Csv())
PANEL_PATH = config('PANEL_PATH', default='dv-rc-ops')
# http:// y www. de este dominio redirigen a https://<dominio> (ver apps/core/middleware.py)
DOMINIO_CANONICO = config('DOMINIO_CANONICO', default='robertrentacarrd.com')

EMPRESA_NOMBRE = config('EMPRESA_NOMBRE', default='Deja Vu Rent Car')
EMPRESA_TELEFONO = config('EMPRESA_TELEFONO', default='')
EMPRESA_DIRECCION = config('EMPRESA_DIRECCION', default='')

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sites',
    'django.contrib.sitemaps',
    'apps.reservas',
    'apps.vehiculos',
    'apps.clientes',
    'apps.core.apps.CoreConfig',
    'apps.calendario',
    'apps.cuentas',
    'apps.mantenimiento',
    'apps.pagos',
    'apps.reportes',
    'apps.configuracion',
    'apps.finanzas',
    'apps.sitio',
    'apps.correos',
]

MIDDLEWARE = [
    'apps.core.middleware.DominioCanonicoMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.middleware.csp.ContentSecurityPolicyMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'apps.core.middleware.InactividadSesionMiddleware',
    'apps.core.middleware.ModuloPermisoMiddleware',
    'apps.core.middleware.LoginRequiredMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'rentcar_project.urls'

LOGIN_URL = 'cuentas:login'
LOGIN_REDIRECT_URL = 'dashboard'
LOGOUT_REDIRECT_URL = 'cuentas:login'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'apps.core.context_processors.panel_usuario',
                'apps.sitio.context_processors.idioma_publico',
            ],
        },
    },
]

WSGI_APPLICATION = 'rentcar_project.wsgi.application'

DB_ENGINE = config('DB_ENGINE', default='django.db.backends.sqlite3')

DATABASES = {
    'default': {
        'ENGINE': DB_ENGINE,
        'NAME': config('DB_NAME', default=str(BASE_DIR / 'db.sqlite3')),
        'USER': config('DB_USER', default=''),
        'PASSWORD': config('DB_PASSWORD', default=''),
        'HOST': config('DB_HOST', default=''),
        'PORT': config('DB_PORT', default=''),
    }
}

if DB_ENGINE == 'django.db.backends.mysql':
    DATABASES['default']['OPTIONS'] = {'charset': 'utf8mb4'}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'es'
# Idiomas del sitio público: español sin prefijo y los demás en /en/, /fr/...
LANGUAGES = [
    ('es', 'Español'),
    ('en', 'English'),
    ('fr', 'Français'),
    ('pt', 'Português'),
    ('de', 'Deutsch'),
    ('it', 'Italiano'),
    ('ru', 'Русский'),
]
TIME_ZONE = 'America/Santo_Domingo'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'public'
STATICFILES_DIRS = [BASE_DIR / 'static']

# El servidor de produccion (LiteSpeed + Passenger) no sirve STATIC_ROOT
# directamente, asi que Whitenoise lo hace desde la propia app Django.
STORAGES = {
    'default': {
        'BACKEND': 'apps.core.storage.AlojamientoStorage',
    },
    'staticfiles': {
        'BACKEND': (
            'whitenoise.storage.CompressedManifestStaticFilesStorage'
            if not DEBUG
            else 'django.contrib.staticfiles.storage.StaticFilesStorage'
        ),
    },
}

WHITENOISE_AUTOREFRESH = True

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Los navegadores solo usarán https durante un año. Sin subdominios: correo y cPanel tienen su propio certificado.
SECURE_HSTS_SECONDS = 0 if DEBUG else 31536000

# De dónde puede cargar cosas una página. 'unsafe-inline' hace falta por los estilos y scripts
# escritos en las plantillas y los que se agregan desde el panel (Sitio web → Avanzado).
_GOOGLE_MEDICION = [
    'https://*.googletagmanager.com', 'https://*.google-analytics.com', 'https://*.analytics.google.com',
]
SECURE_CSP = {
    'default-src': [CSP.SELF],
    'script-src': [CSP.SELF, CSP.UNSAFE_INLINE, *_GOOGLE_MEDICION],
    'style-src': [CSP.SELF, CSP.UNSAFE_INLINE],
    'img-src': [CSP.SELF, 'https:', 'data:', 'blob:'],
    'font-src': [CSP.SELF, 'data:'],
    'connect-src': [CSP.SELF, *_GOOGLE_MEDICION],
    'frame-src': [CSP.SELF, 'https://www.google.com', 'https://maps.google.com', 'https://www.youtube.com'],
    # WhatsApp: pedir una reseña es un formulario que termina allí.
    'form-action': [CSP.SELF, 'https://wa.me', 'https://api.whatsapp.com'],
    'frame-ancestors': [CSP.NONE],
    'object-src': [CSP.NONE],
    'base-uri': [CSP.SELF],
}

# Alojamiento externo de las imágenes públicas (ver apps/core/storage.py).
# Sin clave, todo se guarda en MEDIA_ROOT. Los tests nunca suben nada.
ALOJAMIENTO_URL = config('ALOJAMIENTO_URL', default='https://catalogo.ee-sys.cloud/api/alojamiento/')
ALOJAMIENTO_CLAVE = config('ALOJAMIENTO_CLAVE', default='')
ALOJAMIENTO_PROYECTO = config('ALOJAMIENTO_PROYECTO', default='robert-rent-a-car')
ALOJAMIENTO_ACTIVO = bool(ALOJAMIENTO_CLAVE) and 'test' not in sys.argv

# Videos de entrega/devolución (hasta 100 MB por archivo)
DATA_UPLOAD_MAX_MEMORY_SIZE = 104857600
FILE_UPLOAD_MAX_MEMORY_SIZE = 104857600

SITE_ID = 1

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = config('EMAIL_HOST', default='mail.robertrentacarrd.com')
EMAIL_PORT = config('EMAIL_PORT', default=465, cast=int)
EMAIL_USE_SSL = config('EMAIL_USE_SSL', default=True, cast=bool)
EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER
