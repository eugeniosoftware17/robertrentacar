from django.contrib import admin

from .models import CorreoBaja


@admin.register(CorreoBaja)
class CorreoBajaAdmin(admin.ModelAdmin):
    list_display = ('email', 'creado_en')
    search_fields = ('email',)
