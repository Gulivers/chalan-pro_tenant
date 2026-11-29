# WorkPrice amounts per Category; ContractDetails cdqty/cdamount.

import django.db.models.deletion
from django.db import migrations, models


def forwards_contract_details_qty_amount(apps, schema_editor):
    """Copy legacy trim/rough columns into cdqty/cdamount before dropping them.

    Does not create Category rows nor WorkPriceCategoryAmount — tenants set
    their own Job Types and Piece Work prices.
    """
    ContractDetails = apps.get_model('ctrctsapp', 'ContractDetails')

    for detail in ContractDetails.objects.select_related(
        'contract_details', 'contract_details__crew_category'
    ).all():
        contract = detail.contract_details
        cat_name = ''
        if contract is not None and getattr(contract, 'crew_category_id', None):
            cat = getattr(contract, 'crew_category', None)
            cat_name = (cat.name or '').strip() if cat is not None else ''

        if cat_name.lower() == 'trim':
            qty = detail.cdtrim_qty or 0
            amount = detail.cdtrim or 0
        elif cat_name.lower() == 'rough':
            qty = detail.cdrough_qty or 0
            amount = detail.cdrough or 0
        else:
            if (detail.cdtrim or 0) or (detail.cdtrim_qty or 0):
                qty = detail.cdtrim_qty or 0
                amount = detail.cdtrim or 0
            else:
                qty = detail.cdrough_qty or 0
                amount = detail.cdrough or 0

        detail.cdqty = qty
        detail.cdamount = amount
        detail.save(update_fields=['cdqty', 'cdamount'])


def backwards_noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('crewsapp', '0005_category_budget_schedule_flags'),
        ('ctrctsapp', '0006_contract_crew_category_counterparty'),
    ]

    operations = [
        migrations.CreateModel(
            name='WorkPriceCategoryAmount',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('amount', models.DecimalField(decimal_places=2, default=0, max_digits=10, verbose_name='Amount')),
                (
                    'category',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='work_price_amounts',
                        to='crewsapp.category',
                        verbose_name='Job Type',
                    ),
                ),
                (
                    'work_price',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='category_amounts',
                        to='ctrctsapp.workprice',
                        verbose_name='Work Price',
                    ),
                ),
            ],
            options={
                'verbose_name': 'Work Price Category Amount',
                'verbose_name_plural': 'Work Price Category Amounts',
                'ordering': ['category__name', 'id'],
            },
        ),
        migrations.AddConstraint(
            model_name='workpricecategoryamount',
            constraint=models.UniqueConstraint(
                fields=('work_price', 'category'),
                name='uniq_workprice_category_amount',
            ),
        ),
        migrations.AddField(
            model_name='contractdetails',
            name='cdamount',
            field=models.DecimalField(decimal_places=2, default=0, max_digits=10, verbose_name='Amount'),
        ),
        migrations.AddField(
            model_name='contractdetails',
            name='cdqty',
            field=models.DecimalField(decimal_places=2, default=0, max_digits=10, verbose_name='Qty'),
        ),
        migrations.RunPython(forwards_contract_details_qty_amount, backwards_noop),
        migrations.RemoveField(
            model_name='contractdetails',
            name='cdrough',
        ),
        migrations.RemoveField(
            model_name='contractdetails',
            name='cdrough_qty',
        ),
        migrations.RemoveField(
            model_name='contractdetails',
            name='cdtrim',
        ),
        migrations.RemoveField(
            model_name='contractdetails',
            name='cdtrim_qty',
        ),
        migrations.RemoveField(
            model_name='workprice',
            name='rough',
        ),
        migrations.RemoveField(
            model_name='workprice',
            name='trim',
        ),
    ]
