# Builder SqFt amounts per Category (Job Type).

import django.db.models.deletion
from django.db import migrations, models


def forwards_copy_legacy_sqft(apps, schema_editor):
    Builder = apps.get_model('ctrctsapp', 'Builder')
    BuilderCategoryAmount = apps.get_model('ctrctsapp', 'BuilderCategoryAmount')
    Category = apps.get_model('crewsapp', 'Category')

    def ensure_category(name):
        cat, _ = Category.objects.get_or_create(
            name=name,
            defaults={'include_in_budget': True, 'include_in_schedule': True},
        )
        return cat

    trim_cat = ensure_category('Trim')
    rough_cat = ensure_category('Rough')

    for builder in Builder.objects.all():
        BuilderCategoryAmount.objects.update_or_create(
            builder_id=builder.id,
            category_id=trim_cat.id,
            defaults={'amount': builder.trim_amount or 0},
        )
        BuilderCategoryAmount.objects.update_or_create(
            builder_id=builder.id,
            category_id=rough_cat.id,
            defaults={'amount': builder.rough_amount or 0},
        )


def backwards_noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('crewsapp', '0005_category_budget_schedule_flags'),
        ('ctrctsapp', '0007_workprice_category_amounts_contractdetails_qty'),
    ]

    operations = [
        migrations.CreateModel(
            name='BuilderCategoryAmount',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('amount', models.DecimalField(decimal_places=2, default=0, max_digits=10, verbose_name='SqFt Amount')),
                (
                    'builder',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='category_amounts',
                        to='ctrctsapp.builder',
                        verbose_name='Builder',
                    ),
                ),
                (
                    'category',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='builder_sqft_amounts',
                        to='crewsapp.category',
                        verbose_name='Job Type',
                    ),
                ),
            ],
            options={
                'verbose_name': 'Builder Category Amount',
                'verbose_name_plural': 'Builder Category Amounts',
                'ordering': ['category__name', 'id'],
            },
        ),
        migrations.AddConstraint(
            model_name='buildercategoryamount',
            constraint=models.UniqueConstraint(
                fields=('builder', 'category'),
                name='uniq_builder_category_amount',
            ),
        ),
        migrations.RunPython(forwards_copy_legacy_sqft, backwards_noop),
        migrations.RemoveField(
            model_name='builder',
            name='rough_amount',
        ),
        migrations.RemoveField(
            model_name='builder',
            name='trim_amount',
        ),
    ]
