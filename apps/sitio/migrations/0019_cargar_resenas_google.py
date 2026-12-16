"""Carga las 15 reseñas del perfil de Google, copiadas el 16/12/2026 sin corregir."""
from datetime import date

from django.db import migrations

# (nombre, fecha, texto). Todas son de 5 estrellas.
RESENAS = (
    # Google solo decía «hace 17 semanas» y «hace 37 semanas»: las dos primeras fechas son aproximadas.
    ('Eugenio Jimenez', date(2026, 8, 19), ''),
    ('Oriol Aparicio', date(2026, 4, 1), 'El Señor Roberto ,es lo mejor de RD'),
    ('Yelko Garcia', date(2025, 11, 13), 'Está rencar es la mejor amabilida y confianza Roberto es el mejor Dios los bendiga'),
    ('Marianna Rodriguez', date(2025, 5, 23), ''),
    ('Esmelkis Vasquez', date(2024, 9, 11), ''),
    ('Ramon Leonardo Rodriguez', date(2024, 4, 29), 'el mejor lugar para rental Robert rent a car'),
    ('Luis Gonzales', date(2023, 12, 18), 'Todo bn buen servicio'),
    ('Robert Espina', date(2022, 10, 14), 'Mi papa muy bueno'),
    ('Maria Espinal', date(2022, 8, 22), 'Carros y jippetas nueva último modelo, buen precio y acomodamientos 👍'),
    ('Jesús Alberto Vélez', date(2022, 6, 26), ''),
    ('Luis Jaime', date(2022, 4, 22), ''),
    ('Eustacio Flete', date(2021, 8, 30), 'Excelente servicio muy amable y los mejores precios'),
    ('Alexandra Cepin', date(2021, 7, 23), ''),
    ('Joseph Diaz', date(2021, 2, 18), 'Best rental car in the Dominican Republic'),
    ('Maria Reina Martinez Rosario', date(2019, 1, 14), ''),
)


def cargar(apps, schema_editor):
    Resena = apps.get_model('sitio', 'Resena')
    for nombre, fecha, texto in RESENAS:
        Resena.objects.get_or_create(
            nombre=nombre, fecha=fecha, defaults={'estrellas': 5, 'texto': texto},
        )


class Migration(migrations.Migration):

    dependencies = [('sitio', '0018_resena')]

    operations = [migrations.RunPython(cargar, migrations.RunPython.noop)]
