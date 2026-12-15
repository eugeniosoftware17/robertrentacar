from .i18n import idioma_actual
from .seo import versiones_idioma


def idioma_publico(request):
    return {'idioma_actual': idioma_actual(request), 'versiones_idioma': versiones_idioma(request)}
