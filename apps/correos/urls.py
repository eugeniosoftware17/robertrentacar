from django.urls import path

from . import views

app_name = 'correos'

urlpatterns = [
    path('', views.lista, name='lista'),
    path('nuevo/', views.nuevo, name='nuevo'),
    path('vista-previa/', views.vista_previa, name='vista_previa'),
    path('resena-whatsapp/', views.resena_whatsapp, name='resena_whatsapp'),
    path('<int:pk>/', views.ver, name='ver'),
]
