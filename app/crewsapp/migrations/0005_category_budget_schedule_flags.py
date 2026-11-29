from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('crewsapp', '0004_truck_fleet_fields_and_mileage'),
    ]

    operations = [
        migrations.AddField(
            model_name='category',
            name='include_in_budget',
            field=models.BooleanField(
                default=True,
                help_text='When True, this category appears as a labor line in Budget Templates.',
            ),
        ),
        migrations.AddField(
            model_name='category',
            name='include_in_schedule',
            field=models.BooleanField(
                default=True,
                help_text='When True, this category may participate in operational scheduling.',
            ),
        ),
    ]
