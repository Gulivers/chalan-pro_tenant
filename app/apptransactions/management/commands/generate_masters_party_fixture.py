# -*- coding: utf-8 -*-
"""
Genera apptransactions/fixtures/masters_party.json desde un tenant.

Incluye PartyType + PartyCategory (sin Party).

Fuente canónica en prod VPS: schema division_16_llc (tenant_id=division_16_llc_001).
Default histórico en docs locales: division16.

Uso:
  python manage.py generate_masters_party_fixture --schema division_16_llc
"""
import json
import os

from django.core.management.base import BaseCommand
from django.core.serializers import serialize
from django_tenants.utils import schema_context

from apptransactions.models import PartyCategory, PartyType

DEFAULT_SCHEMA = 'division16'


class Command(BaseCommand):
    help = (
        'Genera masters_party.json (PartyType + PartyCategory) '
        f'desde el tenant canónico. Default schema: {DEFAULT_SCHEMA}.'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--schema',
            type=str,
            default=DEFAULT_SCHEMA,
            help=f'Schema del tenant fuente (default: {DEFAULT_SCHEMA}).',
        )
        parser.add_argument(
            '--output',
            type=str,
            default=None,
            help='Ruta de salida (default: apptransactions/fixtures/masters_party.json)',
        )

    def handle(self, *args, **options):
        schema = options['schema'] or DEFAULT_SCHEMA
        base_dir = os.path.dirname(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        )
        output_path = options['output'] or os.path.join(
            base_dir, 'apptransactions', 'fixtures', 'masters_party.json'
        )

        with schema_context(schema):
            types_qs = PartyType.objects.order_by('pk')
            cats_qs = PartyCategory.objects.order_by('pk')
            types_json = json.loads(serialize('json', types_qs, indent=2))
            cats_json = json.loads(serialize('json', cats_qs, indent=2))
            combined = types_json + cats_json

        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(combined, f, indent=2, ensure_ascii=False)
            f.write('\n')

        self.stdout.write(
            self.style.SUCCESS(
                f'masters_party.json generado desde schema "{schema}" → '
                f'{output_path} '
                f'({len(types_json)} PartyType, {len(cats_json)} PartyCategory)'
            )
        )
