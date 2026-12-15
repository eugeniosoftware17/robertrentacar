import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('vehiculos', '0008_categorias_vehiculo'),
    ]

    operations = [
        migrations.CreateModel(
            name='DireccionAnterior',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('slug', models.SlugField(max_length=120, unique=True, verbose_name='Dirección anterior')),
                ('creado_en', models.DateTimeField(auto_now_add=True)),
                ('vehiculo', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='direcciones_anteriores', to='vehiculos.vehiculo')),
            ],
            options={
                'verbose_name': 'Dirección anterior',
                'verbose_name_plural': 'Direcciones anteriores',
            },
        ),
    ]
