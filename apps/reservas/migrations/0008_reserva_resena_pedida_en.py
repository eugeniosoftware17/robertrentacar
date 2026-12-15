from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('reservas', '0007_reserva_checklist_entrega_reserva_deducible_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='reserva',
            name='resena_pedida_en',
            field=models.DateTimeField(blank=True, editable=False, null=True, verbose_name='Reseña pedida el'),
        ),
    ]
