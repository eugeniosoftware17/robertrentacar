"""Foto y perfil público de Google de las 15 reseñas que cargó la 0019."""
from django.db import migrations

FOTO = 'https://lh3.googleusercontent.com/a-/{}=s96-c'
PERFIL = 'https://www.google.com/maps/contrib/{}/reviews'

# (nombre, perfil, foto). Sin foto: en Google solo tienen una inicial.
PERSONAS = (
    ('Eugenio Jimenez', '107545907790156459409', 'ALV-UjUQuepTagnsz8GM6f8MBak6BWbSN7TnLe9Gaz58YA2rIZdmV7jMmA'),
    ('Oriol Aparicio', '108863887853813099294', ''),
    ('Yelko Garcia', '103844580907606686298', ''),
    ('Marianna Rodriguez', '100612956168753056969', ''),
    ('Esmelkis Vasquez', '103808066547830219600', ''),
    ('Ramon Leonardo Rodriguez', '110700009711667941295', ''),
    ('Luis Gonzales', '101709463895985286225', 'ALV-UjWgv1fB4f5slAGS_WBRZ5xXg3cCDISZ9ZMjsECDVcy6-YF3oJDXlw'),
    ('Robert Espina', '104101506941730928853', 'ALV-UjW-UmbgtGFqt7_ijRMOuUUuEv_7WU8DF57fPtTkYOjsLKn2Igl-rQ'),
    ('Maria Espinal', '116474324611631987523', 'ALV-UjXcW9_MFTx5u-Zj0y3sJacEQhx7NTjA-Ylhi8eVPS_nbTRxiwIZBg'),
    ('Jesús Alberto Vélez', '117838042908310742024', 'ALV-UjXtNX2_Ef8UR3CNwE1Vx0QzCfS1vXoOzAcAHnB1BxBrnG4MEE55lQ'),
    ('Luis Jaime', '108764743432908978571', 'ALV-UjX6FjaW8LK46HGJghyP-9hsUnVh65FwQcucEB9WBmBbx7PNLjAn'),
    ('Eustacio Flete', '103841646552659073361', ''),
    ('Alexandra Cepin', '112794810424730933769', ''),
    ('Joseph Diaz', '100094834537344692182', ''),
    ('Maria Reina Martinez Rosario', '103201132772674053324', 'ALV-UjVUN5rEIh1wZo7vMJq7PTYdsgDP5o0Z2RW7eEfNvEpmjyBqX8wceQ'),
)


def completar(apps, schema_editor):
    Resena = apps.get_model('sitio', 'Resena')
    for nombre, perfil, foto in PERSONAS:
        Resena.objects.filter(nombre=nombre, perfil_url='').update(
            perfil_url=PERFIL.format(perfil), foto_url=FOTO.format(foto) if foto else '',
        )


class Migration(migrations.Migration):

    dependencies = [('sitio', '0020_resena_foto_y_perfil')]

    operations = [migrations.RunPython(completar, migrations.RunPython.noop)]
