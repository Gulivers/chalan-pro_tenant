# Clear WorkPrice/Builder amounts seeded from legacy Trim/Rough columns.
# Tenants configure their own Job Types and prices.

from django.db import migrations


def forwards_clear_seeded_amounts(apps, schema_editor):
    WorkPriceCategoryAmount = apps.get_model('ctrctsapp', 'WorkPriceCategoryAmount')
    BuilderCategoryAmount = apps.get_model('ctrctsapp', 'BuilderCategoryAmount')
    WorkPriceCategoryAmount.objects.all().delete()
    BuilderCategoryAmount.objects.all().delete()


def backwards_noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('ctrctsapp', '0008_builder_category_sqft_amounts'),
    ]

    operations = [
        migrations.RunPython(forwards_clear_seeded_amounts, backwards_noop),
    ]
