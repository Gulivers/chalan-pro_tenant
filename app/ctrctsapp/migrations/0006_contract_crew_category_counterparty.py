# Replace Contract.type (Rough|Trim) with crew_category FK + counterparty_kind.

import django.db.models.deletion
from django.db import migrations, models


def forwards_map_type_to_category(apps, schema_editor):
    Contract = apps.get_model('ctrctsapp', 'Contract')
    Category = apps.get_model('crewsapp', 'Category')
    for contract in Contract.objects.all().iterator():
        legacy = getattr(contract, 'type', None) or 'Rough'
        category, _ = Category.objects.get_or_create(
            name=legacy,
            defaults={
                'include_in_budget': True,
                'include_in_schedule': True,
            },
        )
        contract.crew_category_id = category.id
        if not getattr(contract, 'counterparty_kind', None):
            contract.counterparty_kind = 'builder'
        contract.save(update_fields=['crew_category_id', 'counterparty_kind'])


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('crewsapp', '0005_category_budget_schedule_flags'),
        ('ctrctsapp', '0005_media_upload_to_uuid'),
    ]

    operations = [
        migrations.AddField(
            model_name='contract',
            name='counterparty_kind',
            field=models.CharField(
                choices=[('builder', 'Builder'), ('crew', 'Crew')],
                default='builder',
                max_length=10,
                verbose_name='Counterparty Kind',
            ),
        ),
        migrations.AddField(
            model_name='contract',
            name='crew_category',
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name='contracts',
                to='crewsapp.category',
                verbose_name='Crew Category',
            ),
        ),
        migrations.AddField(
            model_name='contract',
            name='crew',
            field=models.ForeignKey(
                blank=True,
                help_text='Optional crew when counterparty_kind is crew.',
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='contracts',
                to='crewsapp.crew',
                verbose_name='Crew',
            ),
        ),
        migrations.RunPython(forwards_map_type_to_category, noop_reverse),
        migrations.AlterField(
            model_name='contract',
            name='crew_category',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name='contracts',
                to='crewsapp.category',
                verbose_name='Crew Category',
            ),
        ),
        migrations.RemoveField(
            model_name='contract',
            name='type',
        ),
    ]
