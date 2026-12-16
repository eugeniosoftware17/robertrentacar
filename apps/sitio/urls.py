from django.urls import path

from . import views
from .seo import CLAVE_INDEXNOW

app_name = 'sitio'

urlpatterns = [
    path('', views.home, name='home'),
    path('flota/', views.flota, name='flota'),
    path('renta/<slug:slug>/', views.tipo, name='tipo'),
    path('rent-a-car-aeropuerto-cibao-santiago/', views.aeropuerto, name='aeropuerto'),
    path('precios-rent-car-santiago/', views.precios, name='precios'),
    path('rent-a-car-cibao/', views.cibao, name='cibao'),
    path('rent-a-car-puerto-plata/', views.puerto_plata, name='puerto_plata'),
    path('politica-de-privacidad/', views.privacidad, name='privacidad'),
    path('flota/<slug:slug>/', views.vehiculo_detalle, name='vehiculo'),
    path('flota/<int:pk>/', views.vehiculo_detalle_legacy, name='vehiculo_legacy'),
    path('flota/<slug:slug>/disponibilidad/', views.api_disponibilidad, name='api_disponibilidad'),
    path('pagina/<slug:slug>/', views.pagina, name='pagina'),
    path('reservar/<slug:slug>/', views.reservar, name='reservar'),
    path('robots.txt', views.robots_txt, name='robots'),
    path(f'{CLAVE_INDEXNOW}.txt', views.clave_indexnow, name='clave_indexnow'),
    path('idioma/<str:codigo>/', views.cambiar_idioma, name='cambiar_idioma'),
]
