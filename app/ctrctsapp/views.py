import base64
import logging
import json
import math
from decimal import Decimal

from rest_framework.exceptions import PermissionDenied
from rest_framework.views import APIView # Importa la clase APIView de Django Rest Framework, que es la base para crear vistas basadas en clases para APIs
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from django.http import JsonResponse
from rest_framework.permissions import IsAuthenticated, DjangoModelPermissions
from appauth.authentication import TenantJWTAuthentication
from .models import Contract, WorkPrice, ContractDetails, Builder, Job, HouseModel
from .serializers import (
    ContractSerializer, WorkPriceSerializer, ContractDetailsSerializer,
    BuilderSerializer, JobSerializer, HouseModelSerializer,
    JobFilteredByBuilderSerializer, HouseModelFilteredByJobSerializer,
    BuilderListSerializer, JobListSerializer, HouseListSerializer, ContractListSerializer, ContractListLiteSerializer
)
from django.db.models import Sum, Count
from django.db.models.functions import TruncWeek, TruncMonth
from django.utils import timezone
from django.conf import settings
from datetime import datetime, timedelta

from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.auth.models import User
from django.http import JsonResponse, HttpResponse, Http404
from django.template.loader import render_to_string
from .utils import geocode_address
from utils.datatable import handle_datatable_query
from utils.tenant_branding import get_tenant_logo_url, _resolve_tenant

from weasyprint import (
    CSS,
    HTML,
)
from weasyprint.text.fonts import FontConfiguration

logger = logging.getLogger(__name__)


def geocode_view(request):
    """
    Vista para geocodificar una dirección y devolver latitud y longitud.
    """
    address = request.GET.get(
        "address")  # La dirección debe ser pasada como parámetro GET
    if not address:
        return JsonResponse({"error": "Address parameter is required"}, status=400)

    latitude, longitude = geocode_address(address)
    if latitude and longitude:
        return JsonResponse({"address": address, "latitude": latitude, "longitude": longitude})
    else:
        return JsonResponse({"error": "Could not geocode address"}, status=404)


@api_view(['GET'])
# @permission_classes([IsAuthenticated])
def monthly_summary(request): # BarChart.vue component
    # Calcular la fecha de hace 12 meses desde hoy
    twelve_months_ago = timezone.now() - timezone.timedelta(days=365)
    # Consulta que agrupa los contratos por mes y tipo de trabajo (trim o rough)
    summary = (
        Contract.objects
        .filter(doc_type="Contract", date_created__gte=twelve_months_ago) # solo contratos de los últimos 12 meses
        .annotate(month=TruncMonth('date_created'))  # Agrupar por mes
        .values('month', 'crew_category__name')  # Agrupar por categoría de crew
        .annotate(total_contracts=Count('id'))  # Contar contratos por grupo
        .order_by('month', 'crew_category__name')
    )

    # Formatear los datos para devolver en JSON
    result = [
        {
            'month': entry['month'].strftime('%Y-%m'),  # Formato 'YYYY-MM'
            'job_type': entry['crew_category__name'],
            'total_contracts': entry['total_contracts']  # Total de contratos en ese mes/tipo
        }
        for entry in summary
    ]

    return Response(result)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def weekly_summary_list(request): # WeeklySummaryListComponent.vue component
    # Obtener fechas desde los parámetros de la solicitud
    start_date_str = request.GET.get('start_date', '2024-07-01')  # Default si no se proporciona
    end_date_str = request.GET.get('end_date', '2025-08-31')      # Default si no se proporciona

    # Convertir a objetos datetime
    start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
    # end_date = datetime.strptime(end_date_str, '%Y-%m-%d')

    contracts = Contract.objects.filter(
        date_created__gte=start_date, doc_type="Contract"
    ).annotate(week=TruncWeek('date_created')).values(
        'week', 'job__name', 'crew_category__name'
    ).annotate(total_contracts=Count('id')).order_by('week', 'job__name', 'crew_category__name')

    result = []
    for contract in contracts:
        week_start = contract['week']
        week_end = week_start + timedelta(days=6)
        result.append({
            'start_of_week': week_start,
            'end_of_week': week_end,
            'job__name': contract['job__name'],
            'total_contracts': contract['total_contracts'],
        })

    return JsonResponse(result, safe=False)


@api_view(['GET'])
# @permission_classes([IsAuthenticated])
def weekly_summary(request): # AreaChart.vue component
    # Home dashboard: last ~6 months of weekly contract totals (~26 weeks).
    six_months_ago = timezone.now() - timezone.timedelta(weeks=26)

    # Consulta que agrupa por semana y tipo de contrato (Trim o Rough)
    data = (
        Contract.objects
        .filter(doc_type="Contract", date_created__gte=six_months_ago)
        .annotate(week=TruncWeek('date_created'))
        .values('week', 'crew_category__name')
        .annotate(total=Sum('total'), total_contracts=Count('id'))
        .order_by('week', 'crew_category__name')
    )

    # Formatear las fechas de la semana
    formatted_data = [
        {
            "week": entry["week"].strftime('%m-%d-%Y'),  # Formatear la fecha
            "type": entry["crew_category__name"],
            "total": entry["total"],
            "total_contracts": entry["total_contracts"],
        }
        for entry in data
    ]

    return Response(formatted_data)


class ContractViewSet(viewsets.ModelViewSet):
    queryset = Contract.objects.all()
    serializer_class = ContractSerializer
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, DjangoModelPermissions]

    def get_queryset(self):
        """
        Permite filtrar contratos por work_account y/o schedule usando query params.
        Ejemplos:
          /api/contract/?work_account=123
          /api/contract/?schedule=45
        """
        qs = (
            Contract.objects.all()
            .select_related(
                "builder", "job", "house_model", "work_account", "schedule",
                "crew_category", "crew",
            )
        )

        work_account_id = self.request.query_params.get("work_account")
        if work_account_id:
            qs = qs.filter(work_account_id=work_account_id)

        schedule_id = self.request.query_params.get("schedule")
        if schedule_id:
            qs = qs.filter(schedule_id=schedule_id)

        counterparty_kind = self.request.query_params.get("counterparty_kind")
        if counterparty_kind:
            qs = qs.filter(counterparty_kind=counterparty_kind)

        crew_category = self.request.query_params.get("crew_category")
        if crew_category:
            qs = qs.filter(crew_category_id=crew_category)

        doc_type = self.request.query_params.get("doc_type")
        if doc_type:
            qs = qs.filter(doc_type=doc_type)

        builder = self.request.query_params.get("builder")
        if builder:
            qs = qs.filter(builder_id=builder)

        house_model = self.request.query_params.get("house_model")
        if house_model:
            qs = qs.filter(house_model_id=house_model)

        return qs

    def create(self, request, *args, **kwargs):
        # Log the incoming request data
        # print("Request data:", request.data)

        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            self.perform_create(serializer)
            headers = self.get_success_headers(serializer.data)
            return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

        # Log the serializer errors
        logger.error("Serializer errors: %s", serializer.errors)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(
            instance, data=request.data, partial=partial)

        # Log the incoming request data
        #print("Request data (update):", request.data)

        if serializer.is_valid():
            self.perform_update(serializer)
            return Response(serializer.data)

        # Log the serializer errors
        logger.error("Serializer errors: %s", serializer.errors)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['get'], url_path='download-file')
    def download_file(self, request, pk=None):
        """Descarga autenticada del adjunto (no imagen pública)."""
        if not request.user.has_perm('ctrctsapp.view_contract'):
            raise PermissionDenied('You do not have permission to view contracts.')
        contract = self.get_object()
        if not contract.file:
            return Response({'detail': 'No file attached.'}, status=status.HTTP_404_NOT_FOUND)
        from project.media_access import attachment_file_response, resolve_safe_media_path

        full_path = resolve_safe_media_path(contract.file.name)
        return attachment_file_response(full_path, download_name=contract.file.name.split('/')[-1])

    @action(detail=False, methods=['get'], url_path='validate-lot')
    def validate_contract(self, request):
        lot = request.GET.get('lot')
        type_ = request.GET.get('type')
        job_id = request.GET.get('job')
        address = request.GET.get('address')

        if not type_:
            return JsonResponse({'error': 'Type is a required parameter.'}, status=400)

        def duplicate_payload(contract):
            details = []
            if contract.lot:
                details.append(f'Lot {contract.lot}')
            if contract.address:
                details.append(f'Address {contract.address}')
            detail_str = (' ' + ' '.join(details)) if details else ''
            message = (
                f'There is already a contract with this lot or address in '
                f'{contract.type},{detail_str}'
            )
            return JsonResponse({
                'exists': True,
                'message': message,
                'type': contract.type,
                'lot': contract.lot,
                'address': contract.address,
                'id': contract.id,
            })

        # Validar por lote (type_ is legacy category name)
        if lot:
            if job_id == 'S/L':
                match = Contract.objects.filter(
                    lot=lot, crew_category__name=type_, address=address
                ).order_by('id').first()
            else:
                match = Contract.objects.filter(
                    lot=lot, crew_category__name=type_, job_id=job_id
                ).order_by('id').first()
            if match:
                return duplicate_payload(match)

        # Validar por dirección cuando no hay lote (Spot Lot)
        if address and (not lot or lot == ''):
            match = Contract.objects.filter(
                address=address, crew_category__name=type_
            ).order_by('id').first()
            if match:
                return duplicate_payload(match)

        return JsonResponse({'exists': False})
    
    @action(detail=False, methods=['get'], url_path='user-contracts')
    def get_user_contracts(self, request):
        user = request.user
        # Check if the user is in any crew
        user_jobs = Job.objects.filter(crews__members=user)
        # If the user is part of a crew, filter contracts by user's jobs
        if user_jobs.exists(): 
            contracts = Contract.objects.filter(job__in=user_jobs)
        else:
            # If the user is not in any crew, return all contracts
            contracts = Contract.objects.all()
        serializer = self.get_serializer(contracts, many=True)
        return Response(serializer.data)    


    def perform_update(self, serializer):
        # Obtener el objeto original (instancia del contrato)
        instance = self.get_object()

        # Lista de campos relevantes que deben ser monitoreados para cambios
        relevant_fields = ['total', 'total_options', 'comment', 'lot', 'address']

        # Inicializamos la bandera needs_reprint en False
        needs_reprint = instance.needs_reprint  # Mantener el valor actual si no hay cambios

        # Iteramos sobre los campos relevantes para verificar si alguno ha cambiado
        for field in relevant_fields:
            # Obtener el nuevo valor (de la solicitud)
            new_value = self.request.data.get(field, None)
            # Obtener el valor actual del campo en la base de datos
            old_value = getattr(instance, field, None)

            # Compara valores de tipo str
            if isinstance(new_value, str) and isinstance(old_value, str):
                if new_value.strip() != old_value.strip():
                    needs_reprint = True  # Marcar como modificado si hay diferencia
                    break  # Si encontramos una diferencia, no es necesario seguir verificando

            # Compara valores de tipo decimal (por ejemplo, 'total' o 'total_options')
            elif isinstance(new_value, str) and isinstance(old_value, Decimal):
                try:
                    new_value = Decimal(new_value)  # Convertir el nuevo valor a Decimal
                    if new_value != old_value:
                        needs_reprint = True  # Marcar como modificado si hay diferencia
                        break
                except ValueError:
                    pass  # En caso de que no se pueda convertir, no cambiamos needs_reprint

            # Compara otros casos en los que los valores deben ser tratados como str (por ejemplo, 'lot', 'address')
            elif isinstance(new_value, str) and isinstance(old_value, str):
                if new_value.strip() != old_value.strip():
                    needs_reprint = True  # Marcar como modificado si hay diferencia
                    break

        # 🚀 **Modificación clave:** No marcar needs_reprint si es un "Bid"
        if instance.doc_type == 'Bid':
            needs_reprint = False

        # Guardamos el contrato con el valor actualizado de 'needs_reprint'
        serializer.save(needs_reprint=needs_reprint)

        # Realizamos la actualización del contrato
        super().perform_update(serializer)


    @action(detail=True, methods=['put'], url_path='mark-printed')
    def mark_as_printed(self, request, pk=None):
        # Obtener el contrato con el ID proporcionado en la URL
        contract = self.get_object()

        # Actualizar el campo 'needs_reprint' a False
        contract.needs_reprint = False
        contract.save()  # Guardar los cambios en la base de datos

        return Response({'status': 'Contract marked as printed'}) 

    # Remplaza datatable_contracts sin Lazy Load
    # Lazy Load para DataTable de Contratos con filtros por supervisor
    # Obsoleto: datatable-contracts eliminado en favor de contracts-provider

    @action(detail=False, methods=['get'], url_path='contracts-provider')
    def contracts_provider(self, request):
        """
        Provider endpoint para BootstrapVue Next BTable (server-side):
        - page, per_page, search, ordering
        Devuelve: { items: [...], totalRows: N, stats: {...} }
        """
        if not request.user.has_perm('ctrctsapp.view_contract'):
            raise PermissionDenied()
        try:
            page = max(int(request.GET.get('page', 1) or 1), 1)
            per_page = min(max(int(request.GET.get('per_page', 25) or 25), 1), 200)
            search = request.GET.get('search', '').strip()
            ordering = request.GET.get('ordering', '-id')

            qs = Contract.objects.all().select_related('builder', 'job', 'house_model')

            if search:
                from django.db.models import Q
                words = search.split()
                for w in words:
                    q = (
                        Q(id__icontains=w) |
                        Q(doc_type__icontains=w) |
                        Q(type__icontains=w) |
                        Q(builder__name__icontains=w) |
                        Q(job__name__icontains=w) |
                        Q(house_model__name__icontains=w) |
                        Q(lot__icontains=w) |
                        Q(address__icontains=w)
                    )
                    qs = qs.filter(q)

            # Ordering seguro (whitelist; type → crew_category__name — type is a property)
            safe_order_fields = {
                'id': 'id',
                '-id': '-id',
                'doc_type': 'doc_type',
                '-doc_type': '-doc_type',
                'type': 'crew_category__name',
                '-type': '-crew_category__name',
                'date_created': 'date_created',
                '-date_created': '-date_created',
                'lot': 'lot',
                '-lot': '-lot',
                'address': 'address',
                '-address': '-address',
                'sqft': 'sqft',
                '-sqft': '-sqft',
                'total': 'total',
                '-total': '-total',
                'needs_reprint': 'needs_reprint',
                '-needs_reprint': '-needs_reprint',
            }
            qs = qs.order_by(safe_order_fields.get(ordering, '-id'))

            total_rows = qs.count()
            start = (page - 1) * per_page
            end = start + per_page
            page_qs = qs[start:end]

            items = ContractListLiteSerializer(page_qs, many=True).data

            # Opcional: estadísticas superiores
            from django.db.models import Sum, Count
            stats = {
                'total': total_rows,
                'active': total_rows,  # placeholder, ajustar si hay flag
                'inactive': 0,
            }

            return Response({
                'items': items,
                'totalRows': total_rows,
                'stats': stats,
            })
        except Exception:
            logger.exception("contracts_provider error")
            return Response({'detail': 'Could not load contracts.'}, status=500)

class ContractDetailsViewSet(viewsets.ModelViewSet):
    queryset = ContractDetails.objects.all()
    serializer_class = ContractDetailsSerializer
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, DjangoModelPermissions]


class WorkPriceViewSet(viewsets.ModelViewSet):
    queryset = WorkPrice.objects.all().prefetch_related('category_amounts__category')
    serializer_class = WorkPriceSerializer
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, DjangoModelPermissions]

    def get_queryset(self):
        queryset = super().get_queryset()
        builder_id = self.request.query_params.get('builder', None)
        if builder_id:
            queryset = queryset.filter(builders__id=builder_id)
        return queryset.distinct()


class BuilderViewSet(viewsets.ModelViewSet):
    queryset = Builder.objects.all().prefetch_related('category_amounts__category')
    serializer_class = BuilderSerializer
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['is_active']

    def get_queryset(self):
        qs = super().get_queryset()
        params = self.request.query_params
        name = params.get('name')
        rfc = params.get('rfc')
        exclude_id = params.get('exclude_id')

        if name:
            qs = qs.filter(name__iexact=name.strip())
        if rfc:
            qs = qs.filter(rfc=rfc.strip())
        if exclude_id:
            try:
                qs = qs.exclude(pk=int(exclude_id))
            except (TypeError, ValueError):
                pass
        return qs

    @action(detail=True, methods=["get"])
    def workprices(self, request, pk=None):
        """Get Work Prices assigned to a specific Builder"""
        builder = self.get_object()
        work_prices = builder.work_prices.all()
        serializer = WorkPriceSerializer(work_prices, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["post"])
    def assign_workprices(self, request, pk=None):
        """Assign Work Prices to a Builder"""
        builder = self.get_object()
        work_price_ids = request.data.get("work_price_ids", [])

        # Assign selected Work Prices
        builder.work_prices.set(WorkPrice.objects.filter(id__in=work_price_ids))

        return Response({"message": "Assignments updated successfully"}, status=status.HTTP_200_OK)


class JobViewSet(viewsets.ModelViewSet):
    queryset = Job.objects.all().select_related("builder").prefetch_related("crews")
    serializer_class = JobSerializer
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, DjangoModelPermissions]

    @action(detail=False, methods=['get'])
    def jobs_by_builder(self, request):
        builder_id = request.query_params.get('builder_id')
        if builder_id:
            jobs = Job.objects.filter(builder_id=builder_id)
        else:
            jobs = Job.objects.none()
        serializer = JobFilteredByBuilderSerializer(jobs, many=True)
        return Response(serializer.data)


class HouseModelViewSet(viewsets.ModelViewSet):
    queryset = HouseModel.objects.all()
    serializer_class = HouseModelSerializer
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    
    def get_serializer_context(self):
        """
        Add builder_id to serializer context for validation
        """
        context = super().get_serializer_context()
        builder_id = self.request.data.get('builder_id')
        print(f"DEBUG VIEWSET: builder_id from request.data = {builder_id}")
        if builder_id:
            context['builder_id'] = builder_id
        print(f"DEBUG VIEWSET: context = {context}")
        return context

    @action(detail=False, methods=['get'])
    def house_models_by_job(self, request):
        job_id = request.query_params.get('job_id')
        if job_id:
            house_models = HouseModel.objects.filter(jobs__id=job_id)
        else:
            house_models = HouseModel.objects.none()
        serializer = HouseModelFilteredByJobSerializer(house_models, many=True)
        return Response(serializer.data)
    
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_house_model_jobs(request, house_model_id):
    try:
        house_model = HouseModel.objects.get(id=house_model_id)
        jobs = house_model.jobs.all()  # Get all jobs related to the house model

        # Prepare the data to return
        job_data = [
            {
                "id": job.id,
                "name": job.name,
                "builder_id": job.builder.id,
                "builder_name": job.builder.name
            }
            for job in jobs
        ]

        return JsonResponse({"houseModel": {"id": house_model.id, "name": house_model.name}, "jobs": job_data})
    except HouseModel.DoesNotExist:
        return JsonResponse({"error": "House Model not found"}, status=404)


def lighting_circuits(sqft):
  if sqft == 0:
    return 0
  num = sqft * 3 / 120 / 15
  return math.ceil(num)  # Siempre redondea hacia arriba

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def download_contract_pdf(request, contract_id):
    """Sync contract PDF (compat). SPA should use create_contract_pdf_job."""
    from apptransactions.pdf_service import pdf_response_payload
    from .pdf_service import build_contract_pdf

    if not request.user.has_perm('ctrctsapp.view_contract'):
        raise PermissionDenied('You do not have permission to view contracts.')
    try:
        pdf_bytes, filename = build_contract_pdf(contract_id, request)
        return Response(
            pdf_response_payload(pdf_bytes, filename),
            status=status.HTTP_200_OK,
        )
    except Http404:
        logger.error("Contract with id %s not found", contract_id)
        return JsonResponse({"error": "Contract not found"}, status=404)
    except Contract.DoesNotExist:
        logger.error("Contract with id %s not found", contract_id)
        return JsonResponse({"error": "Contract not found"}, status=404)
    except Exception:
        logger.exception("Error generating PDF for contract %s", contract_id)
        return JsonResponse({"detail": "An unexpected error occurred."}, status=500)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_contract_pdf_job(request, contract_id):
    """Enqueue async contract PDF; returns 202 { job_id }."""
    from django.db import connection as db_connection

    from apptransactions.pdf_jobs import PdfJobError, enqueue_pdf_job
    from .pdf_service import build_contract_pdf

    if not request.user.has_perm('ctrctsapp.view_contract'):
        raise PermissionDenied('You do not have permission to view contracts.')
    if not Contract.objects.filter(id=contract_id).exists():
        return JsonResponse({"error": "Contract not found"}, status=404)

    schema_tenant = getattr(db_connection, 'tenant', None)
    schema_name = getattr(schema_tenant, 'schema_name', None) or db_connection.schema_name
    try:
        logo_url = get_tenant_logo_url(request)
        scheme = 'https' if request.is_secure() else 'http'
        job_id = enqueue_pdf_job(
            schema_name=schema_name,
            kind='contract',
            host=request.get_host(),
            scheme=scheme,
            logo_url=logo_url,
            builder=build_contract_pdf,
            builder_args=(contract_id,),
            ref_id=contract_id,
        )
        return Response({'job_id': job_id}, status=status.HTTP_202_ACCEPTED)
    except PdfJobError as exc:
        return Response({'detail': str(exc)}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
    except Exception:
        logger.exception('Error enqueueing contract PDF job %s', contract_id)
        return Response(
            {'detail': 'Could not start PDF job.'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

class BuilderReadOnlyViewSet(viewsets.ReadOnlyModelViewSet):
    """
    This viewset automatically provides `list` and `retrieve` actions.
    """
    queryset = Builder.objects.all()
    serializer_class = BuilderListSerializer
    permission_classes = [IsAuthenticated]


class JobReadOnlyViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = JobListSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Job.objects.all().select_related('builder')
        builder_id = self.request.query_params.get('builder_id')
        q = self.request.query_params.get('q')

        if builder_id:
            qs = qs.filter(builder_id=builder_id)

        if q:
            qs = qs.filter(name__icontains=q)

        return qs.order_by('name')


class HouseReadOnlyViewSet(viewsets.ReadOnlyModelViewSet):
    """
    This viewset automatically provides `list` and `retrieve` actions.
    """
    queryset = HouseModel.objects.all()
    serializer_class = HouseListSerializer
    permission_classes = [IsAuthenticated]
