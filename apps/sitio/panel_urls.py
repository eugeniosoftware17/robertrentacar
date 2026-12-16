from django.urls import path

from . import views

app_name = 'sitio_web'

urlpatterns = [
    path('', views.panel_index, name='panel_index'),
    path('vista-previa/', views.panel_vista_previa_home, name='panel_vista_previa_home'),
    path('vista-previa/pagina/', views.panel_vista_previa_pagina, name='panel_vista_previa_pagina'),
    path('resenas/nueva/', views.panel_resena, name='panel_resena_crear'),
    path('resenas/<int:pk>/', views.panel_resena, name='panel_resena_editar'),
    path('resenas/<int:pk>/eliminar/', views.panel_resena_eliminar, name='panel_resena_eliminar'),
    path('paginas/nueva/', views.panel_pagina_crear, name='panel_pagina_crear'),
    path('paginas/<int:pk>/', views.panel_pagina_editar, name='panel_pagina_editar'),
]
