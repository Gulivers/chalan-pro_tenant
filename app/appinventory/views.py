# Django core
from django.views.generic import TemplateView
from django.db import models, transaction
from django.db.models import (
    F, Sum, OuterRef, Subquery, Count, Max, Q, Prefetch, Value,
    Case, When, IntegerField, DecimalField, ExpressionWrapper,
)
from django.db.models.deletion import ProtectedError
from django.db.models.functions import Coalesce
from django.utils import timezone
from django.db import IntegrityError
from django.http import HttpResponse
from django.core.management import call_command
from django_tenants.utils import get_tenant
import json
import os
import uuid
from decimal import Decimal
# Django REST Framework (DRF)
from rest_framework.exceptions import ValidationError
from rest_framework import status, viewsets
from rest_framework.generics import ListAPIView
from rest_framework.views import APIView
from rest_framework.response import Response
from appauth.authentication import TenantJWTAuthentication
from project.api_permissions import HasDjangoPerm, fixed_server_error, require_user_perm
from rest_framework.decorators import permission_classes, action, api_view
from rest_framework.permissions import (
    IsAuthenticated,
    DjangoModelPermissions,
    AllowAny,
    IsAuthenticatedOrReadOnly
    )
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from utils.datatable import handle_datatable_query
# App Models
from appinventory.models import (
    Product, Stock, Warehouse, ProductCategory,
    ProductBrand, UnitOfMeasure, UnitCategory, PriceType, InventoryMovement, ProductImage,
    SerializedItem, InventoryTransfer,
    )
from django.core.files.base import ContentFile
from apptransactions.models import Document, DocumentLine, DocumentType
# Serializers
from appinventory.serializers import (
    WarehouseSerializer, ProductCategorySerializer, ProductBrandSerializer,
    ProductSerializer, UnitOfMeasureSerializer, UnitCategorySerializer,
    PriceTypeSerializer, ProductListSerializer, ProductDetailSerializer, ProductImageSerializer,
    SerializedItemSerializer, InventoryTransferSerializer,
    )


class DashboardView(TemplateView):
    template_name = "inventory/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Productos con stock bajo el reorder_level
        low_stock_products = (
            Product.objects.filter(is_active=True)
            .annotate(
                total_stock=Subquery(
                    Stock.objects.filter(product=OuterRef('pk'))
                    .values('product')
                    .annotate(qty=Sum('quantity'))
                    .values('qty')[:1]
                )
            )
            .filter(total_stock__lt=F('reorder_level'))
        )

        # Top 5 productos más bajos en stock
        lowest_stock_products = (
            Product.objects.filter(is_active=True)
            .annotate(
                total_stock=Subquery(
                    Stock.objects.filter(product=OuterRef('pk'))
                    .values('product')
                    .annotate(qty=Sum('quantity'))
                    .values('qty')[:1]
                )
            )
            .order_by('total_stock')[:5]
        )

        # Últimos movimientos (últimos 10 documentos con líneas)
        recent_documents = (
            Document.objects.filter(is_active=True)
            .select_related('document_type', 'party')
            .prefetch_related('lines')
            .order_by('-date')[:10]
        )

        # Totales generales
        total_warehouses = Warehouse.objects.filter(is_active=True).count()
        total_products = Product.objects.filter(is_active=True).count()
        total_stock_units = Stock.objects.aggregate(total=Sum('quantity'))['total'] or 0

        context.update({
            'low_stock_products': low_stock_products,
            'lowest_stock_products': lowest_stock_products,
            'recent_documents': recent_documents,
            'total_warehouses': total_warehouses,
            'total_products': total_products,
            'total_stock_units': total_stock_units,
            'page_title': "Inventory Dashboard"
        })

        return context

class WarehouseViewSet(viewsets.ModelViewSet):
    queryset = Warehouse.objects.all()
    serializer_class = WarehouseSerializer
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['is_active']

    @action(detail=False, methods=['patch'], url_path='clear-default')
    def clear_default(self, request):
        """
        Clear all warehouses as default (set is_default=False for all)
        This is used when setting a new warehouse as default
        """
        try:
            Warehouse.objects.filter(is_default=True).update(is_default=False)
            return Response({
                'message': 'All warehouses cleared as default',
                'success': True
            })
        except Exception as e:
            return Response({
                'error': f'Error clearing default warehouses: {str(e)}',
                'success': False
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class InventoryTransferViewSet(viewsets.ModelViewSet):
    queryset = InventoryTransfer.objects.select_related(
        'from_warehouse', 'from_warehouse__truck', 'to_warehouse', 'to_warehouse__truck', 'created_by'
    ).order_by('-created_at')
    serializer_class = InventoryTransferSerializer
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filterset_fields = ['status', 'from_warehouse', 'to_warehouse']
    search_fields = ['description', 'from_warehouse__name', 'to_warehouse__name']


class InventoryTransferListProviderAPIView(APIView):
    """
    Endpoint para provider pattern con paginación, search y ordering.
    Respuesta: { items: [...], totalRows: N }
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            page = int(request.query_params.get('page', 1))
            per_page = int(request.query_params.get('per_page', 25))
            search = request.query_params.get('search', '').strip()
            ordering = request.query_params.get('ordering', '-created_at')

            queryset = InventoryTransfer.objects.select_related(
                'from_warehouse', 'from_warehouse__truck', 'to_warehouse', 'to_warehouse__truck', 'created_by'
            ).order_by('-created_at')

            if search:
                now = timezone.now()
                q_crew_current = (
                    Q(from_warehouse__truck__assignments__unassigned_at__isnull=True) |
                    Q(from_warehouse__truck__assignments__unassigned_at__gt=now)
                )
                q_crew_current_to = (
                    Q(to_warehouse__truck__assignments__unassigned_at__isnull=True) |
                    Q(to_warehouse__truck__assignments__unassigned_at__gt=now)
                )
                queryset = queryset.filter(
                    Q(description__icontains=search) |
                    Q(from_warehouse__name__icontains=search) |
                    Q(to_warehouse__name__icontains=search) |
                    (Q(from_warehouse__truck__assignments__crew__name__icontains=search) & q_crew_current) |
                    (Q(to_warehouse__truck__assignments__crew__name__icontains=search) & q_crew_current_to)
                ).distinct()

            allowed = {'id', '-id', 'created_at', '-created_at', 'description', '-description',
                       'from_warehouse__name', '-from_warehouse__name', 'to_warehouse__name', '-to_warehouse__name'}
            if ordering.strip() in allowed:
                queryset = queryset.order_by(ordering.strip())
            else:
                queryset = queryset.order_by('-created_at')

            total_count = queryset.count()
            start = (page - 1) * per_page
            end = start + per_page
            paginated = queryset[start:end]

            serializer = InventoryTransferSerializer(paginated, many=True)
            return Response({
                'items': serializer.data,
                'totalRows': total_count,
            })
        except (ValueError, TypeError) as e:
            return Response({'error': 'Invalid parameters.', 'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return fixed_server_error(e)


class ProductCategoryViewSet(viewsets.ModelViewSet):
    queryset = ProductCategory.objects.all()
    serializer_class = ProductCategorySerializer
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['is_active']

class UnitCategoryViewSet(viewsets.ModelViewSet):
    queryset = UnitCategory.objects.all()
    serializer_class = UnitCategorySerializer
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    authentication_classes = [TenantJWTAuthentication]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['is_active']

class UnitCategoryListAPIView(ListAPIView):
    queryset = UnitCategory.objects.all()
    serializer_class = UnitCategorySerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [TenantJWTAuthentication]

class ProductBrandViewSet(viewsets.ModelViewSet):
    queryset = ProductBrand.objects.all()
    serializer_class = ProductBrandSerializer
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['is_active', 'is_default']
    
class PriceTypeViewSet(viewsets.ModelViewSet):
    queryset = PriceType.objects.all()
    serializer_class = PriceTypeSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [TenantJWTAuthentication]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['is_active']

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related('unit_default', 'category').prefetch_related('images').all()
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['is_active', 'category', 'brand', 'tracking_mode']
    search_fields = ['name', 'sku', 'model_number']
    ordering_fields = ['name', 'sku', 'model_number', 'created_at']
    ordering = ['name']

    def get_serializer_class(self):
        if self.action == 'list':
            return ProductListSerializer  # Para vistas tipo tabla
        elif self.action == 'retrieve':
            return ProductDetailSerializer  # Para vista detalle o edición
        return ProductSerializer  # Para create, update, partial_update


class ProductImageViewSet(viewsets.ModelViewSet):
    """
    ViewSet para CRUD de imágenes de productos.
    """
    queryset = ProductImage.objects.select_related('product', 'product__brand', 'uploaded_by').all()
    serializer_class = ProductImageSerializer
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['product', 'is_primary']

    def get_serializer_context(self):
        """Agregar request al contexto del serializer para generar URLs absolutas"""
        context = super().get_serializer_context()
        context['request'] = self.request
        return context


class SerializedItemViewSet(viewsets.ModelViewSet):
    """ViewSet for SerializedItem. Supports list by document_id and bulk-update-tags."""
    queryset = SerializedItem.objects.select_related(
        'product', 'current_warehouse', 'document', 'document__document_type',
        'document_line', 'document_line__product',
    ).order_by('-id')
    serializer_class = SerializedItemSerializer
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['document', 'document_line', 'product', 'current_warehouse', 'status', 'condition']
    search_fields = ['asset_tag', 'product__name', 'notes']
    ordering_fields = ['id', 'asset_tag', 'product__name', 'status', 'condition', 'purchase_date', 'created_at']

    @action(detail=False, methods=['patch'], url_path='bulk-update-tags')
    def bulk_update_tags(self, request):
        """
        Batch update asset_tags and notes for multiple SerializedItems.
        Payload: { "items": [ {"id": 12, "asset_tag": "LQCH020233", "notes": "..."}, ... ] }
        """
        items_data = request.data.get('items')
        if not isinstance(items_data, list):
            return Response(
                {'detail': 'Payload must include "items" as an array of {id, asset_tag, notes?}.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        errors = []
        updated = 0
        with transaction.atomic():
            for entry in items_data:
                item_id = entry.get('id')
                asset_tag = (entry.get('asset_tag') or '').strip()
                notes = (entry.get('notes') or '').strip() if 'notes' in entry else None
                if not item_id:
                    errors.append({'index': len(errors), 'detail': 'Missing id.'})
                    continue
                try:
                    item = SerializedItem.objects.get(pk=item_id)
                except SerializedItem.DoesNotExist:
                    errors.append({'id': item_id, 'detail': 'SerializedItem not found.'})
                    continue
                if asset_tag:
                    existing = SerializedItem.objects.filter(asset_tag=asset_tag).exclude(pk=item_id).first()
                    if existing:
                        errors.append({'id': item_id, 'detail': f'Asset tag "{asset_tag}" is already in use.'})
                        continue
                item.asset_tag = asset_tag or None
                if notes is not None:
                    item.notes = notes or ''
                item.save()
                updated += 1
        if errors:
            return Response({'detail': 'Some updates failed.', 'errors': errors}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'message': f'{updated} item(s) updated.'})


class SerializedItemListProviderAPIView(APIView):
    """
    Endpoint para provider pattern con server-side pagination, search y ordering.
    Respuesta: { items: [...], totalRows: N }
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            page = int(request.query_params.get('page', 1))
            per_page = int(request.query_params.get('per_page', 25))
            search = request.query_params.get('search', '').strip()
            ordering = request.query_params.get('ordering', '-id')

            queryset = SerializedItem.objects.select_related(
                'product', 'current_warehouse', 'current_warehouse__truck',
                'document', 'document__document_type',
                'document_line', 'document_line__product',
            ).order_by('-id')

            if search:
                now = timezone.now()
                q_crew_current = (
                    Q(current_warehouse__truck__assignments__unassigned_at__isnull=True) |
                    Q(current_warehouse__truck__assignments__unassigned_at__gt=now)
                )
                queryset = queryset.filter(
                    Q(asset_tag__icontains=search) |
                    Q(product__name__icontains=search) |
                    Q(notes__icontains=search) |
                    Q(current_warehouse__name__icontains=search) |
                    (Q(current_warehouse__truck__assignments__crew__name__icontains=search) & q_crew_current)
                ).distinct()

            product_id = request.query_params.get('product_id')
            if product_id:
                queryset = queryset.filter(product_id=product_id)
            warehouse_id = request.query_params.get('warehouse_id')
            if warehouse_id:
                queryset = queryset.filter(current_warehouse_id=warehouse_id)

            # Validar ordering (un solo campo)
            allowed = {'id', '-id', 'asset_tag', '-asset_tag', 'product__name', '-product__name',
                       'status', '-status', 'condition', '-condition', 'purchase_date', '-purchase_date',
                       'created_at', '-created_at'}
            if ordering.strip() in allowed:
                queryset = queryset.order_by(ordering.strip())
            else:
                queryset = queryset.order_by('-id')

            total_count = queryset.count()
            start = (page - 1) * per_page
            end = start + per_page
            paginated = queryset[start:end]

            serializer = SerializedItemSerializer(paginated, many=True)
            return Response({
                'items': serializer.data,
                'totalRows': total_count,
            })
        except (ValueError, TypeError) as e:
            return Response({'error': 'Invalid parameters.', 'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return fixed_server_error(e)


class ProductImagesByBrandAPIView(APIView):
    """
    Imágenes de un producto (lista plana).
    Conserva claves brands/images_by_brand por compatibilidad con el front,
    con una sola entrada cuando el producto tiene marca.
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, product_id):
        try:
            product = Product.objects.select_related('brand').get(pk=product_id)
            images = (
                ProductImage.objects.filter(product=product)
                .select_related('uploaded_by')
                .order_by('-is_primary', '-uploaded_at')
            )
            images_data = ProductImageSerializer(
                images, many=True, context={'request': request}
            ).data

            brands = []
            images_by_brand = {}
            if product.brand_id:
                brand = product.brand
                brands = [{
                    'id': brand.id,
                    'name': brand.name,
                    'is_default': True,
                }]
                images_by_brand[str(brand.id)] = images_data
            else:
                images_by_brand[''] = images_data

            return Response({
                'product_id': product.id,
                'product_name': product.name,
                'product_sku': product.sku,
                'images': images_data,
                'brands': brands,
                'images_by_brand': images_by_brand,
            })

        except Product.DoesNotExist:
            return Response(
                {'error': 'Product not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return fixed_server_error(e)


class ProductListAPIView(APIView):
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, HasDjangoPerm]
    required_perm = 'appinventory.view_product'

    def get(self, request):
        # Filtrar solo productos activos por defecto
        is_active = request.query_params.get('is_active', 'true')
        if is_active.lower() == 'true':
            products = Product.objects.filter(is_active=True)
        elif is_active.lower() == 'false':
            products = Product.objects.filter(is_active=False)
        else:
            products = Product.objects.all()
            
        return Response([
            {"value": p.id, "label": p.name} for p in products
        ])

class UnitOfMeasureViewSet(viewsets.ModelViewSet):
    queryset = UnitOfMeasure.objects.all()
    serializer_class = UnitOfMeasureSerializer
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['is_active']

class UnitOfMeasureListAPIView(APIView):
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, HasDjangoPerm]
    required_perm = 'appinventory.view_unitofmeasure'

    def get(self, request):
        units = UnitOfMeasure.objects.all()
        return Response([
            {"value": u.id, "label": u.name} for u in units
        ])

class ProductDataTableAPIView(APIView):
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        queryset = Product.objects.select_related('category', 'unit_default', 'brand')
        return handle_datatable_query(
            request,
            queryset,
            ProductListSerializer,
            search_fields=['name', 'sku', 'model_number']
        )

def product_on_hand_annotation(warehouse_id=None):
    """Sum of Stock.quantity (optionally one warehouse); 0 when there are no stock rows."""
    stock_qs = Stock.objects.filter(product=OuterRef('pk'))
    if warehouse_id is not None:
        stock_qs = stock_qs.filter(warehouse_id=warehouse_id)
    return Coalesce(
        Subquery(
            stock_qs.values('product')
            .annotate(qty=Sum('quantity'))
            .values('qty')[:1]
        ),
        Value(Decimal('0')),
        output_field=models.DecimalField(max_digits=12, decimal_places=2),
    )


class ProductListProviderAPIView(APIView):
    """
    Endpoint para provider pattern con server-side pagination, filtering y sorting
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            # Parámetros de paginación
            page = int(request.query_params.get('page', 1))
            per_page = int(request.query_params.get('per_page', 25))
            
            # Parámetros de filtrado
            is_active = request.query_params.get('is_active')
            search = request.query_params.get('search', '').strip()
            category = request.query_params.get('category', '').strip()
            brand = request.query_params.get('brand', '').strip()
            ordering = _safe_ordering(
                request.query_params.get('ordering', '-id'),
                {
                    'id', 'name', 'sku', 'model_number', 'is_active',
                    'tracking_mode', 'category', 'brand', 'unit_default',
                    'total_stock',
                },
                '-id',
            )
            
            # Construir queryset base
            queryset = Product.objects.select_related('category', 'unit_default', 'brand').prefetch_related(
                Prefetch(
                    'images',
                    queryset=ProductImage.objects.order_by('-is_primary', '-uploaded_at'),
                ),
            ).annotate(total_stock=product_on_hand_annotation())
            
            # Aplicar filtros
            if is_active is not None:
                if is_active.lower() == 'true':
                    queryset = queryset.filter(is_active=True)
                elif is_active.lower() == 'false':
                    queryset = queryset.filter(is_active=False)

            if category.isdigit():
                queryset = queryset.filter(category_id=int(category))
            if brand.isdigit():
                queryset = queryset.filter(brand_id=int(brand))
            
            # Aplicar búsqueda por múltiples palabras (cada palabra debe coincidir en al menos un campo)
            if search:
                words = search.split()
                for w in words:
                    q = (
                        Q(name__icontains=w) |
                        Q(sku__icontains=w) |
                        Q(model_number__icontains=w) |
                        Q(category__name__icontains=w) |
                        Q(tracking_mode__icontains=w) |
                        Q(unit_default__name__icontains=w) |
                        Q(brand__name__icontains=w)
                    )
                    if w.isdigit():
                        q = q | Q(id=w)
                    queryset = queryset.filter(q)
            
            # Aplicar ordenamiento
            queryset = queryset.order_by(ordering)
            
            # Calcular totales para estadísticas
            total_count = queryset.count()
            active_count = queryset.filter(is_active=True).count()
            inactive_count = queryset.filter(is_active=False).count()
            
            # Aplicar paginación
            start = (page - 1) * per_page
            end = start + per_page
            paginated_queryset = queryset[start:end]
            
            # Serializar datos
            brand_id = int(brand) if brand.isdigit() else None
            serializer = ProductListSerializer(
                paginated_queryset,
                many=True,
                context={'brand_id': brand_id},
            )
            
            return Response({
                'items': serializer.data,
                'totalRows': total_count,
                'stats': {
                    'total': total_count,
                    'active': active_count,
                    'inactive': inactive_count
                }
            })
            
        except Exception as e:
            return fixed_server_error(e)


def _provider_response(queryset, serializer_class, page, per_page, count_active=None, count_inactive=None):
    """Helper: paginate queryset, serialize, return items + totalRows + stats."""
    total_count = queryset.count()
    active_count = count_active(queryset) if count_active else total_count
    inactive_count = count_inactive(queryset) if count_inactive else 0
    start = (page - 1) * per_page
    end = start + per_page
    paginated = queryset[start:end]
    data = serializer_class(paginated, many=True).data
    return Response({
        'items': data,
        'totalRows': total_count,
        'stats': {'total': total_count, 'active': active_count, 'inactive': inactive_count}
    })


def _safe_ordering(ordering_param, allowed_fields, default='-id'):
    """Return ordering string if allowed, else default."""
    if not ordering_param or ordering_param.lstrip('-') not in allowed_fields:
        return default
    return ordering_param


class WarehouseListProviderAPIView(APIView):
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            page = int(request.query_params.get('page', 1))
            per_page = int(request.query_params.get('per_page', 25))
            search = request.query_params.get('search', '').strip()
            ordering = _safe_ordering(
                request.query_params.get('ordering', '-id'),
                {'id', 'name', 'location', 'is_active', 'is_default'}, '-id'
            )
            queryset = Warehouse.objects.all().order_by(ordering)
            if search:
                words = search.split()
                for w in words:
                    q = Q(name__icontains=w) | Q(location__icontains=w)
                    if w.isdigit():
                        q = q | Q(id=w)
                    queryset = queryset.filter(q)
            return _provider_response(
                queryset, WarehouseSerializer, page, per_page,
                count_active=lambda q: q.filter(is_active=True).count(),
                count_inactive=lambda q: q.filter(is_active=False).count()
            )
        except Exception as e:
            return fixed_server_error(e)


class ProductCategoryListProviderAPIView(APIView):
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            page = int(request.query_params.get('page', 1))
            per_page = int(request.query_params.get('per_page', 25))
            search = request.query_params.get('search', '').strip()
            ordering = _safe_ordering(
                request.query_params.get('ordering', '-id'),
                {'id', 'name', 'description', 'is_active'}, '-id'
            )
            queryset = ProductCategory.objects.all().order_by(ordering)
            if search:
                words = search.split()
                for w in words:
                    q = Q(name__icontains=w) | Q(description__icontains=w)
                    if w.isdigit():
                        q = q | Q(id=w)
                    queryset = queryset.filter(q)
            return _provider_response(
                queryset, ProductCategorySerializer, page, per_page,
                count_active=lambda q: q.filter(is_active=True).count(),
                count_inactive=lambda q: q.filter(is_active=False).count()
            )
        except Exception as e:
            return fixed_server_error(e)


class PriceTypeListProviderAPIView(APIView):
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            page = int(request.query_params.get('page', 1))
            per_page = int(request.query_params.get('per_page', 25))
            search = request.query_params.get('search', '').strip()
            ordering = _safe_ordering(
                request.query_params.get('ordering', '-id'),
                {
                    'id',
                    'name',
                    'description',
                    'is_active',
                    'pricing_method',
                    'margin_percent',
                },
                '-id',
            )
            queryset = PriceType.objects.all().order_by(ordering)
            if search:
                words = search.split()
                for w in words:
                    q = Q(name__icontains=w) | Q(description__icontains=w)
                    if w.isdigit():
                        q = q | Q(id=w)
                    queryset = queryset.filter(q)
            return _provider_response(
                queryset, PriceTypeSerializer, page, per_page,
                count_active=lambda q: q.filter(is_active=True).count(),
                count_inactive=lambda q: q.filter(is_active=False).count()
            )
        except Exception as e:
            return fixed_server_error(e)


class UnitOfMeasureListProviderAPIView(APIView):
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            page = int(request.query_params.get('page', 1))
            per_page = int(request.query_params.get('per_page', 25))
            search = request.query_params.get('search', '').strip()
            ordering_param = request.query_params.get('ordering', '-id')
            if ordering_param.lstrip('-') == 'category_name':
                ordering_param = ordering_param.replace('category_name', 'category__name')
            ordering = _safe_ordering(
                ordering_param,
                {'id', 'name', 'code', 'category__name', 'reference_unit', 'conversion_sign', 'conversion_factor', 'is_active'}, '-id'
            )
            queryset = UnitOfMeasure.objects.select_related('category').order_by(ordering)
            if search:
                words = search.split()
                for w in words:
                    q = (
                        Q(name__icontains=w) |
                        Q(code__icontains=w) |
                        Q(category__name__icontains=w)
                    )
                    if w.isdigit():
                        q = q | Q(id=w)
                    queryset = queryset.filter(q)
            return _provider_response(
                queryset, UnitOfMeasureSerializer, page, per_page,
                count_active=lambda q: q.filter(is_active=True).count(),
                count_inactive=lambda q: q.filter(is_active=False).count()
            )
        except Exception as e:
            return fixed_server_error(e)


class UnitCategoryListProviderAPIView(APIView):
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            page = int(request.query_params.get('page', 1))
            per_page = int(request.query_params.get('per_page', 25))
            search = request.query_params.get('search', '').strip()
            ordering = _safe_ordering(
                request.query_params.get('ordering', '-id'),
                {'id', 'name', 'description', 'is_active'}, '-id'
            )
            queryset = UnitCategory.objects.all().order_by(ordering)
            if search:
                words = search.split()
                for w in words:
                    q = Q(name__icontains=w) | Q(description__icontains=w)
                    if w.isdigit():
                        q = q | Q(id=w)
                    queryset = queryset.filter(q)
            return _provider_response(
                queryset, UnitCategorySerializer, page, per_page,
                count_active=lambda q: q.filter(is_active=True).count(),
                count_inactive=lambda q: q.filter(is_active=False).count()
            )
        except Exception as e:
            return fixed_server_error(e)


class ProductListDirectAPIView(APIView):
    """
    Endpoint que devuelve productos como array directo (sin paginación)
    para compatibilidad con frontend que espera array directo
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            # Parámetros de filtrado
            is_active = request.query_params.get('is_active')
            search = request.query_params.get('search', '').strip()
            ordering = _safe_ordering(
                request.query_params.get('ordering', '-id'),
                {
                    'id', 'name', 'sku', 'model_number', 'is_active',
                    'tracking_mode', 'category', 'brand', 'unit_default',
                },
                '-id',
            )
            
            # Construir queryset
            queryset = Product.objects.select_related('category', 'unit_default', 'brand')
            
            # Aplicar filtros
            if is_active is not None:
                if is_active.lower() == 'true':
                    queryset = queryset.filter(is_active=True)
                elif is_active.lower() == 'false':
                    queryset = queryset.filter(is_active=False)
            
            # Aplicar búsqueda por múltiples palabras (cada palabra debe coincidir en al menos un campo)
            if search:
                words = search.split()
                for w in words:
                    q = (
                        Q(name__icontains=w) |
                        Q(sku__icontains=w) |
                        Q(model_number__icontains=w) |
                        Q(category__name__icontains=w) |
                        Q(tracking_mode__icontains=w) |
                        Q(unit_default__name__icontains=w) |
                        Q(brand__name__icontains=w)
                    )
                    if w.isdigit():
                        q = q | Q(id=w)
                    queryset = queryset.filter(q)
            
            # Aplicar ordenamiento
            queryset = queryset.order_by(ordering)
            
            
            # Serializar datos
            serializer = ProductListSerializer(queryset, many=True)
            
            # Calcular estadísticas
            total_count = queryset.count()
            active_count = queryset.filter(is_active=True).count()
            inactive_count = queryset.filter(is_active=False).count()
            
            return Response(serializer.data)
            
        except Exception as e:
            return fixed_server_error(e)

class ProductBrandsListAPIView(APIView):
    """
    Marca del producto (array de 0–1 elementos por compatibilidad con el front).
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, product_id):
        try:
            product = Product.objects.select_related('brand').get(id=product_id)
            brand = product.brand
            brands_data = []
            if brand and brand.is_active:
                brands_data.append({
                    'id': brand.id,
                    'name': brand.name,
                    'is_default': True,
                })

            return Response({
                'brands': brands_data,
                'default_brand': {
                    'id': brand.id if brand else None,
                    'name': brand.name if brand else None,
                }
            })

        except Product.DoesNotExist:
            return Response({'error': 'Producto no encontrado'}, status=404)
        except Exception as e:
            return fixed_server_error(e)

class ProductBrandsUpdateAPIView(APIView):
    """
    Actualiza la marca única del producto.
    Acepta `brand` (int) o `brands` ([id]) por compatibilidad.
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, HasDjangoPerm]
    required_perm = 'appinventory.change_product'

    def post(self, request, product_id):
        try:
            product = Product.objects.get(id=product_id)
            brand_id = request.data.get('brand')
            if brand_id is None:
                brands_data = request.data.get('brands', [])
                if isinstance(brands_data, list) and brands_data:
                    brand_id = brands_data[0]

            if not brand_id:
                return Response({
                    'error': 'El producto debe tener una marca asignada.'
                }, status=400)

            try:
                brand = ProductBrand.objects.get(id=brand_id)
            except ProductBrand.DoesNotExist:
                return Response({'error': 'La marca no existe.'}, status=400)

            product.brand = brand
            product.save(update_fields=['brand'])

            return Response({
                'message': 'Marca actualizada exitosamente',
                'success': True,
            })

        except Product.DoesNotExist:
            return Response({'error': 'Producto no encontrado'}, status=404)
        except Exception as e:
            return fixed_server_error(e)


def _purchase_unit_cost_for_product(product, unit_id=None):
    """
    Costo de compra para pricing (ProductPrice is_purchase) preferiendo la unidad indicada.
    Retorna (Decimal|None, unit_id usado|None).
    """
    qs = product.prices.filter(is_purchase=True, is_active=True)
    if unit_id:
        row = qs.filter(unit_id=unit_id).first()
        if row:
            return row.price, row.unit_id
    row = qs.order_by('id').first()
    if row:
        return row.price, row.unit_id
    return None, None


class ProductPurchaseCostAPIView(APIView):
    """
    Costo de compra por producto/unidad (para margen/markup en líneas de venta).
    GET /api/products/<id>/purchase-cost/?unit=<unit_id>
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, HasDjangoPerm]
    required_perm = 'appinventory.view_product'

    def get(self, request, product_id):
        try:
            uid = request.query_params.get('unit')
            unit_id = int(uid) if uid not in (None, '') else None
        except (TypeError, ValueError):
            unit_id = None
        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=404)
        cost, used_unit = _purchase_unit_cost_for_product(product, unit_id)
        return Response({
            'unit_cost': float(cost) if cost is not None else None,
            'unit_id': used_unit,
        })


class ProductDefaultPriceAPIView(APIView):
    """
    Endpoint para obtener el precio predeterminado de un producto
    Soporta selección de precio según tipo de documento (compra/venta)
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, HasDjangoPerm]
    required_perm = 'appinventory.view_product'

    def get(self, request, product_id):
        try:
            # Permitir filtrar por brand_id si se especifica
            brand_id = request.query_params.get('brand_id')
            # Nuevo: permitir filtrar por document_type_id
            document_type_id = request.query_params.get('document_type_id')
            
            product = Product.objects.select_related('brand').get(id=product_id)
            
            default_brand = product.brand
            requested_brand = None
            if brand_id and default_brand and str(default_brand.id) == str(brand_id):
                requested_brand = default_brand
            
            brand_to_use = requested_brand or default_brand
            
            # Determinar qué precio usar según el tipo de documento
            default_price = None
            
            if document_type_id:
                try:
                    doc_type = DocumentType.objects.get(id=document_type_id)
                    
                    if doc_type.is_purchase:
                        # Para documentos de compra: tomar el primer precio marcado como Purchase
                        default_price = product.prices.filter(
                            is_purchase=True, 
                            is_active=True
                        ).order_by('id').first()
                    elif doc_type.is_sales:
                        # Para documentos de venta: tomar el precio marcado como default y sale
                        default_price = product.prices.filter(
                            is_sale=True,
                            is_default=True, 
                            is_active=True
                        ).first()
                        
                        # Si no hay precio default de venta, tomar el primero de venta
                        if not default_price:
                            default_price = product.prices.filter(
                                is_sale=True,
                                is_active=True
                            ).order_by('id').first()
                except DocumentType.DoesNotExist:
                    pass
            
            # Fallback: si no se especificó document_type o no se encontró precio específico
            if not default_price:
                # Buscar el precio predeterminado (is_default=True)
                default_price = product.prices.filter(is_default=True, is_active=True).first()
            
            if not default_price:
                # Si no hay precio predeterminado, tomar el primero disponible
                default_price = product.prices.filter(is_active=True).first()
            
            if default_price:
                pu_cost, _pu_uid = _purchase_unit_cost_for_product(product, default_price.unit_id)
                return Response({
                    'unit': default_price.unit.id,
                    'unit_name': default_price.unit.name,
                    'unit_price': default_price.price,
                    'price_type': default_price.price_type.id,
                    'price_type_name': default_price.price_type.name,
                    'purchase_unit_cost': float(pu_cost) if pu_cost is not None else None,
                    'brand': brand_to_use.id if brand_to_use else None,
                    'brand_name': brand_to_use.name if brand_to_use else None,
                    'default_brand': {
                        'id': default_brand.id if default_brand else None,
                        'name': default_brand.name if default_brand else None
                    }
                })
            else:
                pu_cost, _pu_uid = _purchase_unit_cost_for_product(
                    product, product.unit_default_id if product.unit_default_id else None
                )
                return Response({
                    'unit': product.unit_default_id if product.unit_default_id else None,
                    'unit_name': product.unit_default.name if product.unit_default else None,
                    'unit_price': 0,
                    'price_type': None,
                    'price_type_name': None,
                    'purchase_unit_cost': float(pu_cost) if pu_cost is not None else None,
                    'brand': brand_to_use.id if brand_to_use else None,
                    'brand_name': brand_to_use.name if brand_to_use else None,
                    'default_brand': {
                        'id': default_brand.id if default_brand else None,
                        'name': default_brand.name if default_brand else None
                    }
                })
                
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=404)
        except Exception as e:
            return fixed_server_error(e)

class DefaultWarehouseAPIView(APIView):
    """
    Endpoint para obtener el warehouse predeterminado
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            default_warehouse = Warehouse.objects.filter(is_default=True, is_active=True).first()
            
            if default_warehouse:
                return Response({
                    'id': default_warehouse.id,
                    'name': default_warehouse.name,
                })
            else:
                return Response({
                    'id': None,
                    'name': None,
                })
                
        except Exception as e:
            return fixed_server_error(e)


# ===== NUEVAS VISTAS PARA DASHBOARD MEJORADO =====

class TestDashboardAPIView(APIView):
    """
    Vista de prueba para verificar que las URLs funcionan
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({'message': 'Dashboard API is working!'})


class InventoryDashboardMetricsAPIView(APIView):
    """
    Métricas generales del dashboard de inventario
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            # Métricas básicas
            total_products = Product.objects.filter(is_active=True).count()
            total_warehouses = Warehouse.objects.filter(is_active=True).count()
            total_stock_units = Stock.objects.aggregate(total=Sum('quantity'))['total'] or 0
            
            # Calcular valor total del inventario
            total_inventory_value = 0
            for stock in Stock.objects.select_related('product').all():
                default_price = stock.product.prices.filter(is_default=True, is_active=True).first()
                if default_price:
                    total_inventory_value += float(stock.quantity) * float(default_price.price)
            
            # Productos con stock bajo
            low_stock_count = Product.objects.filter(is_active=True).annotate(
                total_stock=Subquery(
                    Stock.objects.filter(product=OuterRef('pk'))
                    .values('product')
                    .annotate(qty=Sum('quantity'))
                    .values('qty')[:1]
                )
            ).filter(total_stock__lt=F('reorder_level')).count()
            
            # Productos vendidos en últimos 30 días
            from datetime import datetime, timedelta
            thirty_days_ago = datetime.now() - timedelta(days=30)
            products_sold = DocumentLine.objects.filter(
                document__document_type__is_sales=True,
                document__date__gte=thirty_days_ago.date(),
                document__is_active=True
            ).values('product').distinct().count()
            
            # Proveedores y clientes activos
            from apptransactions.models import Party
            active_suppliers = Party.objects.filter(supplier_rank__gt=0, is_active=True).count()
            active_customers = Party.objects.filter(customer_rank__gt=0, is_active=True).count()
            
            return Response({
                'total_products': total_products,
                'total_warehouses': total_warehouses,
                'total_stock_units': total_stock_units,
                'total_inventory_value': total_inventory_value,
                'low_stock_count': low_stock_count,
                'products_sold': products_sold,
                'active_suppliers': active_suppliers,
                'active_customers': active_customers
            })
            
        except Exception as e:
            return fixed_server_error(e)


class TopSellingProductsAPIView(APIView):
    """
    Top 25 productos más vendidos por período
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            period_days = int(request.query_params.get('period_days', 30))
            from datetime import datetime, timedelta
            start_date = datetime.now() - timedelta(days=period_days)
            
            # Agregación de ventas por producto
            top_products = DocumentLine.objects.filter(
                document__document_type__is_sales=True,
                document__date__gte=start_date.date(),
                document__is_active=True
            ).values('product').annotate(
                quantity_sold=Sum('quantity'),
                total_value=Sum('final_price'),
                transaction_count=Count('document', distinct=True),
                last_sale_date=Max('document__date')
            ).order_by('-total_value')[:25]
            
            # Enriquecer con datos del producto
            result = []
            for item in top_products:
                product = Product.objects.select_related('category').get(id=item['product'])
                result.append({
                    'id': product.id,
                    'name': product.name,
                    'sku': product.sku,
                    'category': {
                        'id': product.category.id if product.category else None,
                        'name': product.category.name if product.category else None
                    },
                    'quantity_sold': item['quantity_sold'] or 0,
                    'total_value': float(item['total_value'] or 0),
                    'transaction_count': item['transaction_count'] or 0,
                    'last_sale_date': item['last_sale_date']
                })
            
            return Response(result)
            
        except Exception as e:
            return fixed_server_error(e)


class SalesAnalysisAPIView(APIView):
    """
    Análisis completo de ventas con métricas y top productos
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, HasDjangoPerm]
    required_perm = 'apptransactions.view_document'

    def get(self, request):
        try:
            period_days = int(request.query_params.get('period_days', 30))
            from datetime import datetime, timedelta
            start_date = datetime.now() - timedelta(days=period_days)
            
            # Top productos más vendidos
            top_products = DocumentLine.objects.filter(
                document__document_type__is_sales=True,
                document__date__gte=start_date.date(),
                document__is_active=True
            ).values('product').annotate(
                quantity_sold=Sum('quantity'),
                total_value=Sum('final_price'),
                transaction_count=Count('document', distinct=True),
                last_sale_date=Max('document__date')
            ).order_by('-total_value')[:25]
            
            # Enriquecer con datos del producto
            top_products_list = []
            for item in top_products:
                product = Product.objects.select_related('category').get(id=item['product'])
                top_products_list.append({
                    'id': product.id,
                    'name': product.name,
                    'sku': product.sku,
                    'category': {
                        'id': product.category.id if product.category else None,
                        'name': product.category.name if product.category else None
                    },
                    'quantity_sold': item['quantity_sold'] or 0,
                    'total_value': float(item['total_value'] or 0),
                    'transaction_count': item['transaction_count'] or 0,
                    'last_sale_date': item['last_sale_date']
                })
            
            # Métricas de ventas
            total_sales = DocumentLine.objects.filter(
                document__document_type__is_sales=True,
                document__date__gte=start_date.date(),
                document__is_active=True
            ).aggregate(
                total_sales=Sum('final_price'),
                total_quantity=Sum('quantity'),
                transaction_count=Count('document', distinct=True)
            )
            
            # Cálculo de crecimiento (comparar con período anterior)
            previous_start = start_date - timedelta(days=period_days)
            previous_sales = DocumentLine.objects.filter(
                document__document_type__is_sales=True,
                document__date__gte=previous_start.date(),
                document__date__lt=start_date.date(),
                document__is_active=True
            ).aggregate(total_sales=Sum('final_price'))['total_sales'] or 0
            
            current_sales = total_sales['total_sales'] or 0
            growth_percentage = 0
            if previous_sales > 0:
                growth_percentage = ((current_sales - previous_sales) / previous_sales) * 100
            
            metrics = {
                'total_sales': float(current_sales),
                'total_quantity': total_sales['total_quantity'] or 0,
                'transaction_count': total_sales['transaction_count'] or 0,
                'daily_average': float(current_sales) / period_days if period_days > 0 else 0,
                'growth_percentage': round(growth_percentage, 2)
            }
            
            return Response({
                'topSellingProducts': top_products_list,
                'metrics': metrics
            })
            
        except Exception as e:
            return fixed_server_error(e)


class LowStockProductsAPIView(APIView):
    """
    Productos con stock por debajo del nivel de reorden
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            # Productos con stock bajo (por debajo del reorder_level)
            low_stock_products = Product.objects.filter(
                is_active=True
            ).annotate(
                total_stock=Subquery(
                    Stock.objects.filter(product=OuterRef('pk'))
                    .values('product')
                    .annotate(qty=Sum('quantity'))
                    .values('qty')[:1]
                )
            ).filter(
                total_stock__lt=F('reorder_level')
            ).select_related('category', 'brand').order_by('total_stock')
            
            result = []
            for product in low_stock_products:
                # Obtener precio por defecto
                default_price = product.prices.filter(is_default=True, is_active=True).first()
                
                result.append({
                    'id': product.id,
                    'name': product.name,
                    'sku': product.sku,
                    'category': {
                        'id': product.category.id if product.category else None,
                        'name': product.category.name if product.category else None
                    },
                    'brand': {
                        'id': product.get_default_brand().id if product.get_default_brand() else None,
                        'name': product.get_default_brand().name if product.get_default_brand() else None
                    },
                    'current_stock': product.total_stock or 0,
                    'reorder_level': product.reorder_level,
                    'stock_difference': (product.total_stock or 0) - product.reorder_level,
                    'default_price': float(default_price.price) if default_price else 0.0,
                    'stock_value': float(product.total_stock or 0) * float(default_price.price) if default_price else 0.0
                })
            
            return Response(result)
            
        except Exception as e:
            return fixed_server_error(e)


class StockUrgencyReportAPIView(APIView):
    """
    On-screen stock catalog/report: filter by category / brand / status /
    warehouse; list all products (optional attention-only) ordered by restock
    urgency, with thumbnails like the product list.
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, HasDjangoPerm]
    required_perm = 'appinventory.view_product'

    _STATUS_RANK = {
        'critical': 0,
        'out': 1,
        'low': 2,
        'healthy': 3,
    }

    _STATUS_LABEL = {
        0: 'Critical',
        1: 'Out of stock',
        2: 'Low',
        3: 'Healthy',
    }

    @classmethod
    def build_filtered_queryset(cls, request, *, with_images=True):
        """Shared filters for list + Excel export. Returns (queryset, warehouse_id)."""
        search = (request.query_params.get('search') or '').strip()
        category = (request.query_params.get('category') or '').strip()
        brand = (request.query_params.get('brand') or '').strip()
        status_filter = (request.query_params.get('status') or '').strip().lower()
        warehouse = (request.query_params.get('warehouse') or '').strip()
        attention_only = (request.query_params.get('attention_only') or '').lower() in (
            '1', 'true', 'yes',
        )
        warehouse_id = int(warehouse) if warehouse.isdigit() else None

        queryset = Product.objects.filter(is_active=True).select_related(
            'category', 'brand', 'unit_default'
        )
        if with_images:
            queryset = queryset.prefetch_related(
                Prefetch(
                    'images',
                    queryset=ProductImage.objects.order_by(
                        '-is_primary', '-uploaded_at'
                    ),
                ),
            )
        queryset = queryset.annotate(
            total_stock=product_on_hand_annotation(warehouse_id)
        ).annotate(
            stock_difference=ExpressionWrapper(
                F('total_stock') - F('reorder_level'),
                output_field=DecimalField(max_digits=14, decimal_places=2),
            ),
            urgency_rank=Case(
                When(total_stock__lt=0, then=Value(0)),
                When(total_stock=0, then=Value(1)),
                When(total_stock__lt=F('reorder_level'), then=Value(2)),
                default=Value(3),
                output_field=IntegerField(),
            ),
        )

        if category.isdigit():
            queryset = queryset.filter(category_id=int(category))
        if brand.isdigit():
            queryset = queryset.filter(brand_id=int(brand))
        if status_filter in cls._STATUS_RANK:
            queryset = queryset.filter(
                urgency_rank=cls._STATUS_RANK[status_filter]
            )

        if search:
            for word in search.split():
                q = (
                    Q(name__icontains=word)
                    | Q(sku__icontains=word)
                    | Q(model_number__icontains=word)
                    | Q(category__name__icontains=word)
                    | Q(brand__name__icontains=word)
                )
                if word.isdigit():
                    q = q | Q(id=int(word))
                queryset = queryset.filter(q)

        if attention_only:
            queryset = queryset.filter(urgency_rank__lt=3)

        return queryset, warehouse_id

    @classmethod
    def status_label(cls, rank):
        try:
            rank = int(rank)
        except (TypeError, ValueError):
            rank = 3
        return cls._STATUS_LABEL.get(rank, 'Healthy')

    def get(self, request):
        try:
            page = int(request.query_params.get('page', 1))
            per_page = int(request.query_params.get('per_page', 50))
            if page < 1:
                page = 1
            if per_page < 1:
                per_page = 50
            per_page = min(per_page, 200)

            queryset, warehouse_id = self.build_filtered_queryset(request)

            # Clear order before aggregate stats (order_by fields break GROUP BY).
            stats_rows = (
                queryset.order_by()
                .values('urgency_rank')
                .annotate(c=Count('id'))
            )
            stats = {
                'total': 0,
                'critical': 0,
                'out': 0,
                'low': 0,
                'healthy': 0,
            }
            for row in stats_rows:
                count = int(row['c'] or 0)
                stats['total'] += count
                try:
                    rank = int(row['urgency_rank'])
                except (TypeError, ValueError):
                    rank = 3
                if rank == 0:
                    stats['critical'] = count
                elif rank == 1:
                    stats['out'] = count
                elif rank == 2:
                    stats['low'] = count
                else:
                    stats['healthy'] = count

            total_rows = stats['total']
            queryset = queryset.order_by(
                'urgency_rank', 'stock_difference', 'name'
            )
            start = (page - 1) * per_page
            end = start + per_page
            page_items = list(queryset[start:end])

            serialized = ProductListSerializer(
                page_items,
                many=True,
                context={'request': request},
            ).data

            items = []
            for p, row in zip(page_items, serialized):
                stock = p.total_stock if p.total_stock is not None else Decimal('0')
                reorder = (
                    p.reorder_level if p.reorder_level is not None else Decimal('0')
                )
                diff = (
                    p.stock_difference
                    if p.stock_difference is not None
                    else (stock - reorder)
                )
                rank = p.urgency_rank
                if rank == 0:
                    status_code = 'critical'
                elif rank == 1:
                    status_code = 'out'
                elif rank == 2:
                    status_code = 'low'
                else:
                    status_code = 'healthy'
                items.append({
                    **row,
                    'category_id': p.category_id,
                    'brand_id': p.brand_id,
                    'unit': row.get('unit_name'),
                    'current_stock': stock,
                    'total_stock': float(stock),
                    'reorder_level': float(reorder),
                    'stock_difference': float(diff),
                    'urgency_rank': rank,
                    'status': status_code,
                    'warehouse_id': warehouse_id,
                })

            return Response({
                'items': items,
                'totalRows': total_rows,
                'stats': stats,
            })
        except Exception as e:
            return fixed_server_error(e)


class StockUrgencyExportAPIView(APIView):
    """
    Excel export of stock urgency rows using the same filters as the on-screen report.
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, HasDjangoPerm]
    required_perm = 'appinventory.view_product'

    def get(self, request):
        try:
            from datetime import datetime
            import openpyxl
            from django.http import HttpResponse
            from openpyxl.styles import Font, PatternFill, Alignment

            queryset, _warehouse_id = StockUrgencyReportAPIView.build_filtered_queryset(
                request, with_images=False
            )
            queryset = queryset.order_by(
                'urgency_rank', 'stock_difference', 'name'
            )

            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Stock Urgency"

            headers = [
                'Status',
                'Product',
                'SKU',
                'Category',
                'Brand',
                'On hand',
                'Reorder',
                'Gap',
            ]
            header_fill = PatternFill(
                start_color="CCCCCC", end_color="CCCCCC", fill_type="solid"
            )
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True)
                cell.fill = header_fill
                cell.alignment = Alignment(horizontal="left")

            row_num = 2
            for product in queryset.iterator(chunk_size=500):
                stock = (
                    product.total_stock
                    if product.total_stock is not None
                    else Decimal('0')
                )
                reorder = (
                    product.reorder_level
                    if product.reorder_level is not None
                    else Decimal('0')
                )
                diff = (
                    product.stock_difference
                    if product.stock_difference is not None
                    else (stock - reorder)
                )
                brand_name = ''
                if product.brand_id and product.brand:
                    brand_name = product.brand.name
                elif hasattr(product, 'get_default_brand'):
                    default_brand = product.get_default_brand()
                    brand_name = default_brand.name if default_brand else ''

                data = [
                    StockUrgencyReportAPIView.status_label(product.urgency_rank),
                    product.name or '',
                    product.sku or '',
                    product.category.name if product.category else '',
                    brand_name or '',
                    float(stock),
                    float(reorder),
                    float(diff),
                ]
                for col, value in enumerate(data, 1):
                    ws.cell(row=row_num, column=col, value=value)
                row_num += 1

            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        max_length = max(max_length, len(str(cell.value or '')))
                    except Exception:
                        pass
                ws.column_dimensions[column_letter].width = min(max_length + 2, 50)

            response = HttpResponse(
                content_type=(
                    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                )
            )
            stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            response['Content-Disposition'] = (
                f'attachment; filename="stock_urgency_{stamp}.xlsx"'
            )
            wb.save(response)
            return response
        except Exception as e:
            return fixed_server_error(e)


class LowestStockProductsAPIView(APIView):
    """
    Top 25 productos con menor stock
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            # Top 25 productos con menor stock
            lowest_stock_products = Product.objects.filter(
                is_active=True
            ).annotate(
                total_stock=Subquery(
                    Stock.objects.filter(product=OuterRef('pk'))
                    .values('product')
                    .annotate(qty=Sum('quantity'))
                    .values('qty')[:1]
                )
            ).filter(
                total_stock__isnull=False
            ).select_related('category', 'brand').order_by('total_stock')[:25]
            
            result = []
            for product in lowest_stock_products:
                # Obtener precio por defecto
                default_price = product.prices.filter(is_default=True, is_active=True).first()
                
                result.append({
                    'id': product.id,
                    'name': product.name,
                    'sku': product.sku,
                    'category': {
                        'id': product.category.id if product.category else None,
                        'name': product.category.name if product.category else None
                    },
                    'brand': {
                        'id': product.get_default_brand().id if product.get_default_brand() else None,
                        'name': product.get_default_brand().name if product.get_default_brand() else None
                    },
                    'current_stock': product.total_stock or 0,
                    'reorder_level': product.reorder_level,
                    'stock_difference': (product.total_stock or 0) - product.reorder_level,
                    'default_price': float(default_price.price) if default_price else 0.0,
                    'stock_value': float(product.total_stock or 0) * float(default_price.price) if default_price else 0.0,
                    'is_low_stock': (product.total_stock or 0) < product.reorder_level
                })
            
            return Response(result)
            
        except Exception as e:
            return fixed_server_error(e)


class TopCustomersAPIView(APIView):
    """
    Top 10 clientes por volumen de compras
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, HasDjangoPerm]
    required_perm = 'apptransactions.view_document'

    def get(self, request):
        try:
            period_days = int(request.query_params.get('period_days', 90))
            from datetime import datetime, timedelta
            start_date = datetime.now() - timedelta(days=period_days)
            
            # Agregación de ventas por cliente (builder)
            top_customers = Document.objects.filter(
                document_type__is_sales=True,
                date__gte=start_date.date(),
                is_active=True,
                builder__isnull=False
            ).values('builder').annotate(
                total_purchases=Sum('total_amount'),
                transaction_count=Count('id'),
                last_purchase=Max('date')
            ).order_by('-total_purchases')[:10]
            
            # Enriquecer con datos del builder
            result = []
            for item in top_customers:
                from ctrctsapp.models import Builder
                builder = Builder.objects.select_related('party').get(id=item['builder'])
                result.append({
                    'id': builder.id,
                    'name': builder.name,
                    'party': {
                        'id': builder.party.id if builder.party else None,
                        'name': builder.party.name if builder.party else None,
                        'rfc': builder.party.rfc if builder.party else None
                    },
                    'total_purchases': float(item['total_purchases'] or 0),
                    'transaction_count': item['transaction_count'] or 0,
                    'last_purchase': item['last_purchase']
                })
            
            return Response({
                'topCustomers': result,
                'metrics': {
                    'total_customers': len(result),
                    'total_purchases': sum(item['total_purchases'] for item in result),
                    'total_transactions': sum(item['transaction_count'] for item in result)
                }
            })
            
        except Exception as e:
            return fixed_server_error(e)


class TopSuppliersAPIView(APIView):
    """
    Top 10 proveedores por volumen de compras
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, HasDjangoPerm]
    required_perm = 'apptransactions.view_document'

    def get(self, request):
        try:
            period_days = int(request.query_params.get('period_days', 90))
            from datetime import datetime, timedelta
            start_date = datetime.now() - timedelta(days=period_days)
            
            # Agregación de compras por proveedor (builder)
            top_suppliers = Document.objects.filter(
                document_type__is_purchase=True,
                date__gte=start_date.date(),
                is_active=True,
                builder__isnull=False
            ).values('builder').annotate(
                total_purchases=Sum('total_amount'),
                transaction_count=Count('id'),
                last_purchase=Max('date')
            ).order_by('-total_purchases')[:10]
            
            # Enriquecer con datos del builder
            result = []
            for item in top_suppliers:
                from ctrctsapp.models import Builder
                builder = Builder.objects.select_related('party').get(id=item['builder'])
                result.append({
                    'id': builder.id,
                    'name': builder.name,
                    'party': {
                        'id': builder.party.id if builder.party else None,
                        'name': builder.party.name if builder.party else None,
                        'rfc': builder.party.rfc if builder.party else None
                    },
                    'total_purchases': float(item['total_purchases'] or 0),
                    'transaction_count': item['transaction_count'] or 0,
                    'last_purchase': item['last_purchase']
                })
            
            return Response({
                'topSuppliers': result,
                'metrics': {
                    'total_suppliers': len(result),
                    'total_purchases': sum(item['total_purchases'] for item in result),
                    'total_transactions': sum(item['transaction_count'] for item in result)
                }
            })
            
        except Exception as e:
            return fixed_server_error(e)


class CustomersSuppliersComparisonAPIView(APIView):
    """
    Comparación de volumen entre clientes y proveedores por mes
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, HasDjangoPerm]
    required_perm = 'apptransactions.view_document'

    def get(self, request):
        try:
            from datetime import datetime, timedelta
            from django.db.models.functions import TruncMonth
            
            # Últimos 12 meses
            twelve_months_ago = datetime.now() - timedelta(days=365)
            
            # Ventas por mes
            sales_by_month = Document.objects.filter(
                document_type__is_sales=True,
                date__gte=twelve_months_ago.date(),
                is_active=True
            ).annotate(
                month=TruncMonth('date')
            ).values('month').annotate(
                total_sales=Sum('total_amount')
            ).order_by('month')
            
            # Compras por mes
            purchases_by_month = Document.objects.filter(
                document_type__is_purchase=True,
                date__gte=twelve_months_ago.date(),
                is_active=True
            ).annotate(
                month=TruncMonth('date')
            ).values('month').annotate(
                total_purchases=Sum('total_amount')
            ).order_by('month')
            
            # Crear diccionario para facilitar la combinación
            sales_dict = {item['month'].strftime('%Y-%m'): float(item['total_sales'] or 0) for item in sales_by_month}
            purchases_dict = {item['month'].strftime('%Y-%m'): float(item['total_purchases'] or 0) for item in purchases_by_month}
            
            # Generar datos para los últimos 12 meses
            result = []
            for i in range(12):
                date = datetime.now() - timedelta(days=30*i)
                month_key = date.strftime('%Y-%m')
                month_name = date.strftime('%b')
                
                result.append({
                    'month': month_name,
                    'sales': sales_dict.get(month_key, 0),
                    'purchases': purchases_dict.get(month_key, 0)
                })
            
            result.reverse()  # Ordenar cronológicamente
            
            return Response(result)
            
        except Exception as e:
            return fixed_server_error(e)


class ProductMovementsReportAPIView(APIView):
    """
    Reporte de movimientos de productos con filtros
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            from datetime import datetime, timedelta
            from django.utils import timezone
            
            # Filtros
            start_date = request.query_params.get('start_date')
            end_date = request.query_params.get('end_date')
            document_type = request.query_params.get('document_type')
            warehouse_id = request.query_params.get('warehouse_id')
            
            # Fechas por defecto (últimos 30 días)
            if not start_date:
                start_date = (timezone.now() - timedelta(days=30)).date()
            else:
                start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
                
            if not end_date:
                end_date = timezone.now().date()
            else:
                end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
            
            # Convertir fechas a datetime para incluir todo el día
            # Usar un enfoque más simple y directo
            start_datetime = datetime.combine(start_date, datetime.min.time())
            end_datetime = datetime.combine(end_date, datetime.max.time())
            
            # Query base con filtro de datetime preciso
            movements = InventoryMovement.objects.filter(
                timestamp__gte=start_datetime,
                timestamp__lte=end_datetime
            ).select_related('product', 'warehouse', 'created_by')
            
            # Aplicar filtros adicionales
            if document_type:
                # Buscar los IDs de documentos que correspondan al tipo de documento seleccionado
                from apptransactions.models import DocumentType, Document
                try:
                    doc_type_obj = DocumentType.objects.get(id=document_type)
                    
                    # Obtener todos los documentos de este tipo
                    document_ids = Document.objects.filter(
                        document_type_id=document_type,
                        is_active=True
                    ).values_list('id', flat=True)
                    
                    # Filtrar movimientos por IDs de documentos
                    movements = movements.filter(document__in=[str(doc_id) for doc_id in document_ids])
                    # Log estratégico único
                    print(f"ProductMovements: Filtered by {doc_type_obj.type_code}, found {movements.count()} movements")
                except DocumentType.DoesNotExist:
                    pass
            if warehouse_id:
                movements = movements.filter(warehouse_id=warehouse_id)
            
            # Ordenar por fecha más reciente
            movements = movements.order_by('-timestamp')[:100]  # Limitar a 100 registros
            
            # Serializar datos
            result = []
            for movement in movements:
                result.append({
                    'id': movement.id,
                    'date': movement.timestamp.date(),
                    'time': movement.timestamp.time(),
                    'product': {
                        'id': movement.product.id,
                        'name': movement.product.name,
                        'sku': movement.product.sku
                    },
                    'warehouse': {
                        'id': movement.warehouse.id,
                        'name': movement.warehouse.name
                    },
                    'quantity': float(movement.quantity),
                    'movement_type': movement.get_movement_type_display(),
                    'reason': movement.reason,
                    'document': movement.document,
                    'created_by': {
                        'id': movement.created_by.id if movement.created_by else None,
                        'username': movement.created_by.username if movement.created_by else 'Sistema'
                    }
                })
            
            return Response(result)
            
        except Exception as e:
            return fixed_server_error(e)


class ProductMovementsExportAPIView(APIView):
    """
    Export product movements report to Excel
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, HasDjangoPerm]
    required_perm = 'appinventory.view_product'

    def get(self, request):
        try:
            from datetime import datetime, timedelta
            from django.utils import timezone
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment
            from django.http import HttpResponse
            
            # Get filters
            start_date = request.query_params.get('start_date')
            end_date = request.query_params.get('end_date')
            document_type = request.query_params.get('document_type')
            warehouse_id = request.query_params.get('warehouse_id')
            
            # Default dates (last 30 days)
            if not start_date:
                start_date = (timezone.now() - timedelta(days=30)).date()
            else:
                start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
                
            if not end_date:
                end_date = timezone.now().date()
            else:
                end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
            
            # Convert dates to datetime to include the entire day
            # Use a simpler and more direct approach
            start_datetime = datetime.combine(start_date, datetime.min.time())
            end_datetime = datetime.combine(end_date, datetime.max.time())
            
            # Base query with precise datetime filter
            movements = InventoryMovement.objects.filter(
                timestamp__gte=start_datetime,
                timestamp__lte=end_datetime
            ).select_related('product', 'warehouse', 'created_by')
            
            # Apply additional filters
            if document_type:
                # Buscar los IDs de documentos que correspondan al tipo de documento seleccionado
                from apptransactions.models import DocumentType, Document
                try:
                    doc_type_obj = DocumentType.objects.get(id=document_type)
                    
                    # Obtener todos los documentos de este tipo
                    document_ids = Document.objects.filter(
                        document_type_id=document_type,
                        is_active=True
                    ).values_list('id', flat=True)
                    
                    # Filtrar movimientos por IDs de documentos
                    movements = movements.filter(document__in=[str(doc_id) for doc_id in document_ids])
                except DocumentType.DoesNotExist:
                    pass  # Si no existe el tipo de documento, no aplicar filtro
            if warehouse_id:
                movements = movements.filter(warehouse_id=warehouse_id)
            
            # Order by most recent
            movements = movements.order_by('-timestamp')
            
            # Create Excel workbook
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Product Movements Report"
            
            # Headers
            headers = ['Date', 'Time', 'Type', 'Product Name', 'SKU', 'Quantity', 'Warehouse', 'Document', 'User', 'Reason']
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
                cell.alignment = Alignment(horizontal="center")
            
            # Data
            for row, movement in enumerate(movements, 2):
                ws.cell(row=row, column=1, value=movement.timestamp.date())
                ws.cell(row=row, column=2, value=movement.timestamp.time())
                ws.cell(row=row, column=3, value=movement.get_movement_type_display())
                ws.cell(row=row, column=4, value=movement.product.name)
                ws.cell(row=row, column=5, value=movement.product.sku)
                ws.cell(row=row, column=6, value=float(movement.quantity))
                ws.cell(row=row, column=7, value=movement.warehouse.name)
                ws.cell(row=row, column=8, value=movement.document or 'N/A')
                ws.cell(row=row, column=9, value=movement.created_by.username if movement.created_by else 'System')
                ws.cell(row=row, column=10, value=movement.reason or '')
            
            # Auto-adjust column widths
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width
            
            # Create response
            response = HttpResponse(
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="product_movements_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx"'
            
            wb.save(response)
            return response
            
        except Exception as e:
            return fixed_server_error(e)


# ===== EXPORT VIEWS =====

class SalesByProductExportAPIView(APIView):
    """
    Export sales data by product to Excel
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, HasDjangoPerm]
    required_perm = 'apptransactions.view_document'

    def get(self, request):
        try:
            from datetime import datetime, timedelta
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment
            from django.http import HttpResponse
            
            period_days = int(request.query_params.get('period_days', 30))
            start_date = datetime.now() - timedelta(days=period_days)
            
            # Get sales data by product
            sales_data = DocumentLine.objects.filter(
                document__document_type__is_sales=True,
                document__date__gte=start_date.date(),
                document__is_active=True
            ).values('product').annotate(
                product_name=F('product__name'),
                product_sku=F('product__sku'),
                total_quantity=Sum('quantity'),
                total_value=Sum('final_price'),
                transaction_count=Count('document', distinct=True)
            ).order_by('-total_value')
            
            # Create Excel workbook
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Sales by Product"
            
            # Headers
            headers = ['Product Name', 'SKU', 'Total Quantity', 'Total Value', 'Transactions']
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
                cell.alignment = Alignment(horizontal="center")
            
            # Data
            for row, item in enumerate(sales_data, 2):
                ws.cell(row=row, column=1, value=item['product_name'])
                ws.cell(row=row, column=2, value=item['product_sku'])
                ws.cell(row=row, column=3, value=float(item['total_quantity'] or 0))
                ws.cell(row=row, column=4, value=float(item['total_value'] or 0))
                ws.cell(row=row, column=5, value=item['transaction_count'] or 0)
            
            # Auto-adjust column widths
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width
            
            # Create response
            response = HttpResponse(
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="sales_by_product_{datetime.now().strftime("%Y%m%d")}.xlsx"'
            
            wb.save(response)
            return response
            
        except Exception as e:
            return fixed_server_error(e)


class SalesByCustomerExportAPIView(APIView):
    """
    Export sales data by customer to Excel
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, HasDjangoPerm]
    required_perm = 'apptransactions.view_document'

    def get(self, request):
        try:
            from datetime import datetime, timedelta
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment
            from django.http import HttpResponse
            
            period_days = int(request.query_params.get('period_days', 30))
            start_date = datetime.now() - timedelta(days=period_days)
            
            # Get sales data by customer
            sales_data = Document.objects.filter(
                document_type__is_sales=True,
                date__gte=start_date.date(),
                is_active=True,
                builder__isnull=False
            ).values('builder').annotate(
                customer_name=F('builder__name'),
                total_purchases=Sum('total_amount'),
                transaction_count=Count('id'),
                last_purchase=Max('date')
            ).order_by('-total_purchases')
            
            # Create Excel workbook
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Sales by Customer"
            
            # Headers
            headers = ['Customer Name', 'Total Purchases', 'Transactions', 'Last Purchase']
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
                cell.alignment = Alignment(horizontal="center")
            
            # Data
            for row, item in enumerate(sales_data, 2):
                ws.cell(row=row, column=1, value=item['customer_name'])
                ws.cell(row=row, column=2, value=float(item['total_purchases'] or 0))
                ws.cell(row=row, column=3, value=item['transaction_count'] or 0)
                ws.cell(row=row, column=4, value=item['last_purchase'].strftime('%Y-%m-%d') if item['last_purchase'] else '')
            
            # Auto-adjust column widths
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width
            
            # Create response
            response = HttpResponse(
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="sales_by_customer_{datetime.now().strftime("%Y%m%d")}.xlsx"'
            
            wb.save(response)
            return response
            
        except Exception as e:
            return fixed_server_error(e)


class SalesByPeriodExportAPIView(APIView):
    """
    Export sales data by period to Excel
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, HasDjangoPerm]
    required_perm = 'apptransactions.view_document'

    def get(self, request):
        try:
            from datetime import datetime, timedelta
            from django.db.models.functions import TruncMonth
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment
            from django.http import HttpResponse
            
            # Get sales data by month for last 12 months
            twelve_months_ago = datetime.now() - timedelta(days=365)
            
            sales_data = Document.objects.filter(
                document_type__is_sales=True,
                date__gte=twelve_months_ago.date(),
                is_active=True
            ).annotate(
                month=TruncMonth('date')
            ).values('month').annotate(
                total_sales=Sum('total_amount'),
                transaction_count=Count('id')
            ).order_by('month')
            
            # Create Excel workbook
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Sales by Period"
            
            # Headers
            headers = ['Month', 'Total Sales', 'Transactions']
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
                cell.alignment = Alignment(horizontal="center")
            
            # Data
            for row, item in enumerate(sales_data, 2):
                ws.cell(row=row, column=1, value=item['month'].strftime('%Y-%m'))
                ws.cell(row=row, column=2, value=float(item['total_sales'] or 0))
                ws.cell(row=row, column=3, value=item['transaction_count'] or 0)
            
            # Auto-adjust column widths
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width
            
            # Create response
            response = HttpResponse(
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="sales_by_period_{datetime.now().strftime("%Y%m%d")}.xlsx"'
            
            wb.save(response)
            return response
            
        except Exception as e:
            return fixed_server_error(e)


class FinancialSummaryExportAPIView(APIView):
    """
    Export financial summary to Excel
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, HasDjangoPerm]
    required_perm = 'apptransactions.view_document'

    def get(self, request):
        try:
            from datetime import datetime, timedelta
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment
            from django.http import HttpResponse
            
            period_days = int(request.query_params.get('period_days', 30))
            start_date = datetime.now() - timedelta(days=period_days)
            
            # Get financial summary data
            sales_summary = DocumentLine.objects.filter(
                document__document_type__is_sales=True,
                document__date__gte=start_date.date(),
                document__is_active=True
            ).aggregate(
                total_sales=Sum('final_price'),
                total_quantity=Sum('quantity'),
                transaction_count=Count('document', distinct=True)
            )
            
            # Create Excel workbook
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Financial Summary"
            
            # Headers
            headers = ['Metric', 'Value']
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
                cell.alignment = Alignment(horizontal="center")
            
            # Data
            data = [
                ['Total Sales', float(sales_summary['total_sales'] or 0)],
                ['Total Quantity Sold', sales_summary['total_quantity'] or 0],
                ['Total Transactions', sales_summary['transaction_count'] or 0],
                ['Average Sale Value', float(sales_summary['total_sales'] or 0) / max(sales_summary['transaction_count'] or 1, 1)],
                ['Period (Days)', period_days],
                ['Report Date', datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
            ]
            
            for row, (metric, value) in enumerate(data, 2):
                ws.cell(row=row, column=1, value=metric)
                ws.cell(row=row, column=2, value=value)
            
            # Auto-adjust column widths
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width
            
            # Create response
            response = HttpResponse(
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="financial_summary_{datetime.now().strftime("%Y%m%d")}.xlsx"'
            
            wb.save(response)
            return response
            
        except Exception as e:
            return fixed_server_error(e)


# ===== STOCK EXPORT VIEWS =====

class StockByWarehouseExportAPIView(APIView):
    """
    Export stock data by warehouse to Excel
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, HasDjangoPerm]
    required_perm = 'appinventory.view_product'

    def get(self, request):
        try:
            from datetime import datetime
            import openpyxl
            from django.http import HttpResponse
            from openpyxl.styles import Font, PatternFill, Alignment
            
            # Crear workbook
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Stock by Warehouse"
            
            # Headers
            headers = ['Warehouse', 'Product', 'SKU', 'Category', 'Brand', 'Current Stock', 'Reorder Level', 'Status', 'Stock Value']
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
                cell.alignment = Alignment(horizontal="center")
            
            # Obtener datos de stock por almacén
            from .models import Stock, Warehouse
            stock_data = Stock.objects.select_related('product', 'warehouse', 'product__category', 'product__brand').all()
            
            row = 2
            for stock in stock_data:
                product = stock.product
                warehouse = stock.warehouse
                
                # Obtener precio por defecto
                default_price = product.prices.filter(is_default=True, is_active=True).first()
                stock_value = float(stock.quantity) * float(default_price.price) if default_price else 0.0
                
                # Determinar status
                status = "Low Stock" if stock.quantity < product.reorder_level else "OK"
                
                data = [
                    warehouse.name,
                    product.name,
                    product.sku,
                    product.category.name if product.category else 'N/A',
                    product.get_default_brand().name if product.get_default_brand() else 'N/A',
                    stock.quantity,
                    product.reorder_level,
                    status,
                    stock_value
                ]
                
                for col, value in enumerate(data, 1):
                    ws.cell(row=row, column=col, value=value)
                
                row += 1
            
            # Auto-adjust column widths
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width
            
            # Create response
            response = HttpResponse(
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="stock_by_warehouse_{datetime.now().strftime("%Y%m%d")}.xlsx"'
            
            wb.save(response)
            return response
            
        except Exception as e:
            return fixed_server_error(e)


class CompleteStockExportAPIView(APIView):
    """
    Export complete stock inventory to Excel
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, HasDjangoPerm]
    required_perm = 'appinventory.view_product'

    def get(self, request):
        try:
            from datetime import datetime
            import openpyxl
            from django.http import HttpResponse
            from openpyxl.styles import Font, PatternFill, Alignment
            
            # Crear workbook
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Complete Stock"
            
            # Headers
            headers = ['Product', 'SKU', 'Category', 'Brand', 'Total Stock', 'Reorder Level', 'Status', 'Stock Value']
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
                cell.alignment = Alignment(horizontal="center")
            
            # Obtener productos con stock total
            products = Product.objects.filter(is_active=True).annotate(
                total_stock=Subquery(
                    Stock.objects.filter(product=OuterRef('pk'))
                    .values('product')
                    .annotate(qty=Sum('quantity'))
                    .values('qty')[:1]
                )
            ).select_related('category', 'brand').order_by('name')
            
            row = 2
            for product in products:
                # Obtener precio por defecto
                default_price = product.prices.filter(is_default=True, is_active=True).first()
                stock_value = float(product.total_stock or 0) * float(default_price.price) if default_price else 0.0
                
                # Determinar status
                status = "Low Stock" if (product.total_stock or 0) < product.reorder_level else "OK"
                
                data = [
                    product.name,
                    product.sku,
                    product.category.name if product.category else 'N/A',
                    product.get_default_brand().name if product.get_default_brand() else 'N/A',
                    product.total_stock or 0,
                    product.reorder_level,
                    status,
                    stock_value
                ]
                
                for col, value in enumerate(data, 1):
                    ws.cell(row=row, column=col, value=value)
                
                row += 1
            
            # Auto-adjust column widths
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width
            
            # Create response
            response = HttpResponse(
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="complete_stock_{datetime.now().strftime("%Y%m%d")}.xlsx"'
            
            wb.save(response)
            return response
            
        except Exception as e:
            return fixed_server_error(e)


class LowStockProductsExportAPIView(APIView):
    """
    Export low stock products to Excel
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, HasDjangoPerm]
    required_perm = 'appinventory.view_product'

    def get(self, request):
        try:
            from datetime import datetime
            import openpyxl
            from django.http import HttpResponse
            from openpyxl.styles import Font, PatternFill, Alignment
            
            # Crear workbook
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Low Stock Products"
            
            # Headers
            headers = ['Product', 'SKU', 'Category', 'Brand', 'Current Stock', 'Reorder Level', 'Stock Difference', 'Status', 'Stock Value']
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
                cell.alignment = Alignment(horizontal="center")
            
            # Obtener productos con stock bajo
            low_stock_products = Product.objects.filter(
                is_active=True
            ).annotate(
                total_stock=Subquery(
                    Stock.objects.filter(product=OuterRef('pk'))
                    .values('product')
                    .annotate(qty=Sum('quantity'))
                    .values('qty')[:1]
                )
            ).filter(
                total_stock__lt=F('reorder_level')
            ).select_related('category', 'brand').order_by('total_stock')
            
            row = 2
            for product in low_stock_products:
                # Obtener precio por defecto
                default_price = product.prices.filter(is_default=True, is_active=True).first()
                stock_value = float(product.total_stock or 0) * float(default_price.price) if default_price else 0.0
                
                # Determinar status
                status = "Out of Stock" if (product.total_stock or 0) == 0 else "Low Stock"
                stock_difference = (product.total_stock or 0) - product.reorder_level
                
                data = [
                    product.name,
                    product.sku,
                    product.category.name if product.category else 'N/A',
                    product.get_default_brand().name if product.get_default_brand() else 'N/A',
                    product.total_stock or 0,
                    product.reorder_level,
                    stock_difference,
                    status,
                    stock_value
                ]
                
                for col, value in enumerate(data, 1):
                    ws.cell(row=row, column=col, value=value)
                
                row += 1
            
            # Auto-adjust column widths
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width
            
            # Create response
            response = HttpResponse(
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="low_stock_products_{datetime.now().strftime("%Y%m%d")}.xlsx"'
            
            wb.save(response)
            return response
            
        except Exception as e:
            return fixed_server_error(e)


class StockReportExportAPIView(APIView):
    """
    Export comprehensive stock report to Excel
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, HasDjangoPerm]
    required_perm = 'appinventory.view_product'

    def get(self, request):
        try:
            from datetime import datetime
            import openpyxl
            from django.http import HttpResponse
            from openpyxl.styles import Font, PatternFill, Alignment
            
            # Crear workbook
            wb = openpyxl.Workbook()
            
            # Hoja 1: Resumen de Stock
            ws1 = wb.active
            ws1.title = "Stock Summary"
            
            # Headers
            headers = ['Product', 'SKU', 'Category', 'Brand', 'Total Stock', 'Reorder Level', 'Status', 'Stock Value']
            for col, header in enumerate(headers, 1):
                cell = ws1.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
                cell.alignment = Alignment(horizontal="center")
            
            # Obtener todos los productos
            products = Product.objects.filter(is_active=True).annotate(
                total_stock=Subquery(
                    Stock.objects.filter(product=OuterRef('pk'))
                    .values('product')
                    .annotate(qty=Sum('quantity'))
                    .values('qty')[:1]
                )
            ).select_related('category', 'brand').order_by('name')
            
            row = 2
            for product in products:
                # Obtener precio por defecto
                default_price = product.prices.filter(is_default=True, is_active=True).first()
                stock_value = float(product.total_stock or 0) * float(default_price.price) if default_price else 0.0
                
                # Determinar status
                status = "Low Stock" if (product.total_stock or 0) < product.reorder_level else "OK"
                
                data = [
                    product.name,
                    product.sku,
                    product.category.name if product.category else 'N/A',
                    product.get_default_brand().name if product.get_default_brand() else 'N/A',
                    product.total_stock or 0,
                    product.reorder_level,
                    status,
                    stock_value
                ]
                
                for col, value in enumerate(data, 1):
                    ws1.cell(row=row, column=col, value=value)
                
                row += 1
            
            # Hoja 2: Stock por Almacén
            ws2 = wb.create_sheet("Stock by Warehouse")
            
            # Headers
            headers2 = ['Warehouse', 'Product', 'SKU', 'Current Stock', 'Reorder Level', 'Status']
            for col, header in enumerate(headers2, 1):
                cell = ws2.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
                cell.alignment = Alignment(horizontal="center")
            
            # Obtener datos de stock por almacén
            stock_data = Stock.objects.select_related('product', 'warehouse').all()
            
            row = 2
            for stock in stock_data:
                product = stock.product
                warehouse = stock.warehouse
                
                # Determinar status
                status = "Low Stock" if stock.quantity < product.reorder_level else "OK"
                
                data = [
                    warehouse.name,
                    product.name,
                    product.sku,
                    stock.quantity,
                    product.reorder_level,
                    status
                ]
                
                for col, value in enumerate(data, 1):
                    ws2.cell(row=row, column=col, value=value)
                
                row += 1
            
            # Auto-adjust column widths para ambas hojas
            for ws in [ws1, ws2]:
                for column in ws.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 50)
                    ws.column_dimensions[column_letter].width = adjusted_width
            
            # Create response
            response = HttpResponse(
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="stock_report_{datetime.now().strftime("%Y%m%d")}.xlsx"'
            
            wb.save(response)
            return response
            
        except Exception as e:
            return fixed_server_error(e)


# ===== CUSTOMERS & SUPPLIERS EXPORT VIEWS =====

class CustomersListExportAPIView(APIView):
    """
    Export customers list to Excel
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, HasDjangoPerm]
    required_perm = 'apptransactions.view_document'

    def get(self, request):
        try:
            from datetime import datetime
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment
            from django.http import HttpResponse
            from ctrctsapp.models import Builder
            
            # Create Excel workbook
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Customers List"
            
            # Headers
            headers = ['Customer Name', 'Party Name', 'RFC', 'Total Purchases', 'Transactions', 'Last Purchase']
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
                cell.alignment = Alignment(horizontal="center")
            
            # Get customers data (builders with sales)
            customers_data = Document.objects.filter(
                document_type__is_sales=True,
                is_active=True,
                builder__isnull=False
            ).values('builder').annotate(
                customer_name=F('builder__name'),
                party_name=F('builder__party__name'),
                rfc=F('builder__party__rfc'),
                total_purchases=Sum('total_amount'),
                transaction_count=Count('id'),
                last_purchase=Max('date')
            ).order_by('-total_purchases')
            
            # Data
            for row, item in enumerate(customers_data, 2):
                ws.cell(row=row, column=1, value=item['customer_name'])
                ws.cell(row=row, column=2, value=item['party_name'])
                ws.cell(row=row, column=3, value=item['rfc'])
                ws.cell(row=row, column=4, value=float(item['total_purchases'] or 0))
                ws.cell(row=row, column=5, value=item['transaction_count'] or 0)
                ws.cell(row=row, column=6, value=item['last_purchase'].strftime('%Y-%m-%d') if item['last_purchase'] else '')
            
            # Auto-adjust column widths
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width
            
            # Create response
            response = HttpResponse(
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="customers_list_{datetime.now().strftime("%Y%m%d")}.xlsx"'
            
            wb.save(response)
            return response
            
        except Exception as e:
            return fixed_server_error(e)


class SuppliersListExportAPIView(APIView):
    """
    Export suppliers list to Excel
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, HasDjangoPerm]
    required_perm = 'apptransactions.view_document'

    def get(self, request):
        try:
            from datetime import datetime
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment
            from django.http import HttpResponse
            from ctrctsapp.models import Builder
            
            # Create Excel workbook
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Suppliers List"
            
            # Headers
            headers = ['Supplier Name', 'Party Name', 'RFC', 'Total Purchases', 'Transactions', 'Last Purchase']
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
                cell.alignment = Alignment(horizontal="center")
            
            # Get suppliers data (builders with purchases)
            suppliers_data = Document.objects.filter(
                document_type__is_purchase=True,
                is_active=True,
                builder__isnull=False
            ).values('builder').annotate(
                supplier_name=F('builder__name'),
                party_name=F('builder__party__name'),
                rfc=F('builder__party__rfc'),
                total_purchases=Sum('total_amount'),
                transaction_count=Count('id'),
                last_purchase=Max('date')
            ).order_by('-total_purchases')
            
            # Data
            for row, item in enumerate(suppliers_data, 2):
                ws.cell(row=row, column=1, value=item['supplier_name'])
                ws.cell(row=row, column=2, value=item['party_name'])
                ws.cell(row=row, column=3, value=item['rfc'])
                ws.cell(row=row, column=4, value=float(item['total_purchases'] or 0))
                ws.cell(row=row, column=5, value=item['transaction_count'] or 0)
                ws.cell(row=row, column=6, value=item['last_purchase'].strftime('%Y-%m-%d') if item['last_purchase'] else '')
            
            # Auto-adjust column widths
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width
            
            # Create response
            response = HttpResponse(
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="suppliers_list_{datetime.now().strftime("%Y%m%d")}.xlsx"'
            
            wb.save(response)
            return response
            
        except Exception as e:
            return fixed_server_error(e)


class ComparativeAnalysisExportAPIView(APIView):
    """
    Export comparative analysis between customers and suppliers to Excel
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, HasDjangoPerm]
    required_perm = 'apptransactions.view_document'

    def get(self, request):
        try:
            from datetime import datetime
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment
            from django.http import HttpResponse
            
            # Create Excel workbook
            wb = openpyxl.Workbook()
            
            # Sheet 1: Sales vs Purchases Comparison
            ws1 = wb.active
            ws1.title = "Sales vs Purchases"
            
            # Headers
            headers = ['Month', 'Total Sales', 'Total Purchases', 'Net Profit', 'Growth Rate']
            for col, header in enumerate(headers, 1):
                cell = ws1.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
                cell.alignment = Alignment(horizontal="center")
            
            # Get monthly data for last 12 months
            from datetime import timedelta
            from django.db.models.functions import TruncMonth
            
            twelve_months_ago = datetime.now() - timedelta(days=365)
            
            # Sales by month
            sales_by_month = Document.objects.filter(
                document_type__is_sales=True,
                date__gte=twelve_months_ago.date(),
                is_active=True
            ).annotate(
                month=TruncMonth('date')
            ).values('month').annotate(
                total_sales=Sum('total_amount')
            ).order_by('month')
            
            # Purchases by month
            purchases_by_month = Document.objects.filter(
                document_type__is_purchase=True,
                date__gte=twelve_months_ago.date(),
                is_active=True
            ).annotate(
                month=TruncMonth('date')
            ).values('month').annotate(
                total_purchases=Sum('total_amount')
            ).order_by('month')
            
            # Create dictionaries for easy lookup
            sales_dict = {item['month'].strftime('%Y-%m'): float(item['total_sales'] or 0) for item in sales_by_month}
            purchases_dict = {item['month'].strftime('%Y-%m'): float(item['total_purchases'] or 0) for item in purchases_by_month}
            
            # Generate data for last 12 months
            row = 2
            previous_sales = 0
            for i in range(12):
                date = datetime.now() - timedelta(days=30*i)
                month_key = date.strftime('%Y-%m')
                month_name = date.strftime('%b %Y')
                
                sales = sales_dict.get(month_key, 0)
                purchases = purchases_dict.get(month_key, 0)
                net_profit = sales - purchases
                
                # Calculate growth rate
                growth_rate = 0
                if previous_sales > 0:
                    growth_rate = ((sales - previous_sales) / previous_sales) * 100
                
                data = [month_name, sales, purchases, net_profit, f"{growth_rate:.1f}%"]
                for col, value in enumerate(data, 1):
                    ws1.cell(row=row, column=col, value=value)
                
                previous_sales = sales
                row += 1
            
            # Sheet 2: Top Customers vs Top Suppliers
            ws2 = wb.create_sheet("Top Customers vs Suppliers")
            
            # Headers
            headers2 = ['Rank', 'Customer/Supplier', 'Type', 'Total Amount', 'Transactions', 'Last Activity']
            for col, header in enumerate(headers2, 1):
                cell = ws2.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
                cell.alignment = Alignment(horizontal="center")
            
            # Get top customers
            top_customers = Document.objects.filter(
                document_type__is_sales=True,
                date__gte=twelve_months_ago.date(),
                is_active=True,
                builder__isnull=False
            ).values('builder').annotate(
                name=F('builder__name'),
                total_amount=Sum('total_amount'),
                transaction_count=Count('id'),
                last_activity=Max('date')
            ).order_by('-total_amount')[:10]
            
            # Get top suppliers
            top_suppliers = Document.objects.filter(
                document_type__is_purchase=True,
                date__gte=twelve_months_ago.date(),
                is_active=True,
                builder__isnull=False
            ).values('builder').annotate(
                name=F('builder__name'),
                total_amount=Sum('total_amount'),
                transaction_count=Count('id'),
                last_activity=Max('date')
            ).order_by('-total_amount')[:10]
            
            row = 2
            # Add customers
            for idx, customer in enumerate(top_customers, 1):
                data = [
                    idx,
                    customer['name'],
                    'Customer',
                    float(customer['total_amount'] or 0),
                    customer['transaction_count'] or 0,
                    customer['last_activity'].strftime('%Y-%m-%d') if customer['last_activity'] else ''
                ]
                for col, value in enumerate(data, 1):
                    ws2.cell(row=row, column=col, value=value)
                row += 1
            
            # Add suppliers
            for idx, supplier in enumerate(top_suppliers, 1):
                data = [
                    idx,
                    supplier['name'],
                    'Supplier',
                    float(supplier['total_amount'] or 0),
                    supplier['transaction_count'] or 0,
                    supplier['last_activity'].strftime('%Y-%m-%d') if supplier['last_activity'] else ''
                ]
                for col, value in enumerate(data, 1):
                    ws2.cell(row=row, column=col, value=value)
                row += 1
            
            # Auto-adjust column widths for both sheets
            for ws in [ws1, ws2]:
                for column in ws.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 50)
                    ws.column_dimensions[column_letter].width = adjusted_width
            
            # Create response
            response = HttpResponse(
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="comparative_analysis_{datetime.now().strftime("%Y%m%d")}.xlsx"'
            
            wb.save(response)
            return response
            
        except Exception as e:
            return fixed_server_error(e)


class TrendsExportAPIView(APIView):
    """
    Export monthly trends analysis to Excel
    """
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, HasDjangoPerm]
    required_perm = 'apptransactions.view_document'

    def get(self, request):
        try:
            from datetime import datetime
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment
            from django.http import HttpResponse
            
            # Create Excel workbook
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Monthly Trends"
            
            # Headers
            headers = ['Month', 'Sales', 'Purchases', 'Net Profit', 'Growth %', 'Transactions', 'Avg Transaction']
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
                cell.alignment = Alignment(horizontal="center")
            
            # Get monthly trends data
            from datetime import timedelta
            from django.db.models.functions import TruncMonth
            
            twelve_months_ago = datetime.now() - timedelta(days=365)
            
            # Sales by month
            sales_by_month = Document.objects.filter(
                document_type__is_sales=True,
                date__gte=twelve_months_ago.date(),
                is_active=True
            ).annotate(
                month=TruncMonth('date')
            ).values('month').annotate(
                total_sales=Sum('total_amount'),
                transaction_count=Count('id')
            ).order_by('month')
            
            # Purchases by month
            purchases_by_month = Document.objects.filter(
                document_type__is_purchase=True,
                date__gte=twelve_months_ago.date(),
                is_active=True
            ).annotate(
                month=TruncMonth('date')
            ).values('month').annotate(
                total_purchases=Sum('total_amount')
            ).order_by('month')
            
            # Create dictionaries for easy lookup
            sales_dict = {item['month'].strftime('%Y-%m'): {
                'sales': float(item['total_sales'] or 0),
                'transactions': item['transaction_count'] or 0
            } for item in sales_by_month}
            
            purchases_dict = {item['month'].strftime('%Y-%m'): float(item['total_purchases'] or 0) for item in purchases_by_month}
            
            # Generate data for last 12 months
            row = 2
            previous_sales = 0
            for i in range(12):
                date = datetime.now() - timedelta(days=30*i)
                month_key = date.strftime('%Y-%m')
                month_name = date.strftime('%b %Y')
                
                sales_data = sales_dict.get(month_key, {'sales': 0, 'transactions': 0})
                sales = sales_data['sales']
                transactions = sales_data['transactions']
                purchases = purchases_dict.get(month_key, 0)
                net_profit = sales - purchases
                
                # Calculate growth rate
                growth_rate = 0
                if previous_sales > 0:
                    growth_rate = ((sales - previous_sales) / previous_sales) * 100
                
                # Calculate average transaction
                avg_transaction = sales / max(transactions, 1) if transactions > 0 else 0
                
                data = [
                    month_name,
                    sales,
                    purchases,
                    net_profit,
                    f"{growth_rate:.1f}%",
                    transactions,
                    avg_transaction
                ]
                for col, value in enumerate(data, 1):
                    ws.cell(row=row, column=col, value=value)
                
                previous_sales = sales
                row += 1
            
            # Auto-adjust column widths
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width
            
            # Create response
            response = HttpResponse(
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="trends_analysis_{datetime.now().strftime("%Y%m%d")}.xlsx"'
            
            wb.save(response)
            return response
            
        except Exception as e:
            return fixed_server_error(e)


class InventoryMasterDataExcelDownloadAPIView(APIView):
    """
    Vista para descargar un archivo Excel con los datos maestros de inventario
    pre-generado desde el fixture JSON, organizado en pestañas por modelo.
    El archivo Excel debe ser generado previamente usando el management command:
    python manage.py generate_masters_inventory_excel
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            # Verificar que el usuario sea admin
            if not request.user.is_staff:
                return Response(
                    {'error': 'Solo administradores pueden acceder a esta funcionalidad.'},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            # Obtener el tenant actual
            tenant = get_tenant(request)
            if not tenant:
                return Response(
                    {'error': 'No se pudo determinar el tenant actual.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Ruta del archivo Excel pre-generado
            from django.conf import settings
            excel_path = os.path.join(
                settings.BASE_DIR,
                'appinventory',
                'static',
                'appinventory',
                'masters_inventory.xlsx'
            )
            
            if not os.path.exists(excel_path):
                return Response(
                    {'error': 'Archivo Excel no encontrado. Por favor, ejecute el comando: python manage.py generate_masters_inventory_excel'},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Leer y servir el archivo
            from django.http import FileResponse
            from datetime import datetime
            
            response = FileResponse(
                open(excel_path, 'rb'),
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="masters_inventory_{datetime.now().strftime("%Y%m%d")}.xlsx"'
            
            return response
            
        except Exception as e:
            return Response(
                {'error': f'Error al descargar Excel: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class InventoryMasterDataPreviewAPIView(APIView):
    """
    Vista para obtener el estado de importación de datos maestros.
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        try:
            # Verificar que el usuario sea admin
            if not request.user.is_staff:
                return Response(
                    {'error': 'Solo administradores pueden acceder a esta funcionalidad.'},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            # Obtener el tenant actual
            tenant = get_tenant(request)
            if not tenant:
                return Response(
                    {'error': 'No se pudo determinar el tenant actual.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            return Response({
                'seed_done': tenant.seed_inventory_done if hasattr(tenant, 'seed_inventory_done') else False
            })
            
        except Exception as e:
            return Response(
                {'error': f'Error al obtener estado: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


def _copy_fixture_product_images_to_media():
    """
    Copia el repo de imágenes (appinventory/fixtures/media/products/) a MEDIA_ROOT/products/.
    Preserva subcarpetas (p. ej. products/{product_id}/{brand_id}/file.jpg) para que
    coincidan con las rutas de masters_productimage.json.
    Fuente canónica del repo: tenant division16 (export_fixture_product_images).
    Se llama ANTES de loaddata en el master data import.
    """
    import shutil
    from django.conf import settings as django_settings
    base_dir = getattr(django_settings, 'BASE_DIR', None)
    if not base_dir:
        return 0
    media_root = getattr(django_settings, 'MEDIA_ROOT', None) or os.path.join(base_dir, 'media')
    repo_products = os.path.join(base_dir, 'appinventory', 'fixtures', 'media', 'products')
    if not os.path.isdir(repo_products):
        return 0
    dest_base = os.path.join(media_root, 'products')
    os.makedirs(dest_base, exist_ok=True)
    copied = 0
    for root, _dirs, files in os.walk(repo_products):
        rel = os.path.relpath(root, repo_products)
        dest_dir = dest_base if rel == '.' else os.path.join(dest_base, rel)
        os.makedirs(dest_dir, exist_ok=True)
        for fname in files:
            src = os.path.join(root, fname)
            if not os.path.isfile(src):
                continue
            dest = os.path.join(dest_dir, fname)
            if not os.path.exists(dest) or os.path.getmtime(src) > os.path.getmtime(dest):
                shutil.copy2(src, dest)
            copied += 1
    return copied


def _sync_fixture_product_images():
    """
    Crea registros ProductImage desde MEDIA_ROOT/products/{product_id}/[brand_id/]*.jpg
    tras loaddata cuando no hay masters_productimage.json.
    Soporta layout legacy products/{product_id}/{brand_id}/ y plano products/{product_id}/.
    """
    from django.conf import settings as django_settings
    media_root = getattr(django_settings, 'MEDIA_ROOT', None)
    if not media_root:
        base_dir = getattr(django_settings, 'BASE_DIR', None)
        media_root = os.path.join(base_dir, 'media') if base_dir else None
    if not media_root:
        return 0
    products_base = os.path.join(media_root, 'products')
    if not os.path.isdir(products_base):
        return 0
    created = 0
    for product_id_str in os.listdir(products_base):
        product_dir = os.path.join(products_base, product_id_str)
        if not os.path.isdir(product_dir) or not product_id_str.isdigit():
            continue
        try:
            product = Product.objects.get(pk=int(product_id_str))
        except (ValueError, Product.DoesNotExist):
            continue
        if ProductImage.objects.filter(product=product).exists():
            continue

        candidate_dirs = [product_dir]
        for name in os.listdir(product_dir):
            sub = os.path.join(product_dir, name)
            if os.path.isdir(sub):
                candidate_dirs.append(sub)

        jpg_path = None
        jpg_name = None
        for d in candidate_dirs:
            jpgs = [f for f in os.listdir(d) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))]
            if jpgs:
                jpg_name = jpgs[0]
                jpg_path = os.path.join(d, jpg_name)
                break
        if not jpg_path or not os.path.isfile(jpg_path):
            continue
        try:
            with open(jpg_path, 'rb') as f:
                content = f.read()
            pi = ProductImage(
                product=product,
                is_primary=True,
                uploaded_by=None,
                description='',
            )
            pi.image.save(jpg_name, ContentFile(content), save=False)
            pi.save()
            created += 1
        except Exception:
            pass
    return created


class InventoryMasterDataImportAPIView(APIView):
    """
    Vista para importar datos maestros de inventario al tenant actual.
    Es transaccional: si falla, no deja datos parciales.
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        try:
            # Verificar que el usuario sea admin
            if not request.user.is_staff:
                return Response(
                    {'error': 'Solo administradores pueden importar datos maestros.'},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            # Obtener el tenant actual
            from django_tenants.utils import get_tenant
            tenant = get_tenant(request)
            if not tenant:
                return Response(
                    {'error': 'No se pudo determinar el tenant actual.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Verificar si ya se importaron los datos
            if hasattr(tenant, 'seed_inventory_done') and tenant.seed_inventory_done:
                return Response(
                    {'error': 'Los datos maestros ya han sido importados para este tenant.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Verificar confirmación
            confirm = request.data.get('confirm', False)
            if not confirm:
                return Response(
                    {'error': 'Debe confirmar la importación de los datos maestros.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            include_favorites = bool(request.data.get('include_favorites', False))
            
            # Ruta del archivo de fixtures
            from django.conf import settings
            fixture_path = os.path.join(
                settings.BASE_DIR,
                'appinventory',
                'fixtures',
                'masters_inventory.json'
            )
            
            if not os.path.exists(fixture_path):
                return Response(
                    {'error': 'Archivo de datos maestros no encontrado.'},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Copiar repo de imágenes a MEDIA_ROOT (media_volume en Docker) para que las rutas del fixture existan
            images_copied = _copy_fixture_product_images_to_media()
            
            # Cargar masters_inventory.json SIN ProductImage (se cargan aparte o se sincronizan)
            with open(fixture_path, 'r', encoding='utf-8') as f:
                fixture_data = json.load(f)
            fixture_without_images = [item for item in fixture_data if item.get('model') != 'appinventory.productimage']
            # Anular truck_id en Warehouse para evitar FK crewsapp_truck (no existe en tenant destino)
            for item in fixture_without_images:
                if item.get('model') == 'appinventory.warehouse' and item.get('fields', {}).get('truck'):
                    item['fields']['truck'] = None

            # Compat: fixtures viejos con brands M2M → brand FK; quitar assignment de imágenes
            first_brand_pk = None
            for item in fixture_data:
                if item.get('model') == 'appinventory.productbrand':
                    first_brand_pk = item.get('pk')
                    break
            if first_brand_pk is None:
                first_brand_pk = 1

            assignment_brand_map = {}
            fixture_assignment_path = os.path.join(
                settings.BASE_DIR,
                'appinventory',
                'fixtures',
                'productbrandassignment.json',
            )
            if os.path.exists(fixture_assignment_path):
                with open(fixture_assignment_path, 'r', encoding='utf-8') as f:
                    for item in json.load(f):
                        if item.get('model') != 'appinventory.productbrandassignment':
                            continue
                        fields = item.get('fields') or {}
                        assignment_brand_map[item.get('pk')] = fields.get('brand')
                        product_pk = fields.get('product')
                        brand_pk = fields.get('brand')
                        if product_pk and brand_pk:
                            for prod in fixture_without_images:
                                if prod.get('model') == 'appinventory.product' and prod.get('pk') == product_pk:
                                    pfields = prod.setdefault('fields', {})
                                    if not pfields.get('brand'):
                                        pfields['brand'] = brand_pk
                                    pfields.pop('brands', None)
                                    break

            for item in fixture_without_images:
                if item.get('model') == 'appinventory.product':
                    fields = item.setdefault('fields', {})
                    fields.pop('brands', None)
                    if not fields.get('brand'):
                        fields['brand'] = first_brand_pk

            import tempfile
            tmp_fixture_path = None
            with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as tmp:
                json.dump(fixture_without_images, tmp, indent=2, ensure_ascii=False)
                tmp_fixture_path = tmp.name
            
            fixture_productimage_path = os.path.join(
                settings.BASE_DIR,
                'appinventory',
                'fixtures',
                'masters_productimage.json'
            )
            
            # Importar dentro de una transacción
            with transaction.atomic():
                try:
                    call_command('loaddata', tmp_fixture_path, verbosity=0)

                    # Absence Reasons (fixture aparte, como masters_document_type)
                    absence_synced = 0
                    fixture_absence_path = os.path.join(
                        settings.BASE_DIR,
                        'appschedule',
                        'fixtures',
                        'masters_absence_reason.json',
                    )
                    if os.path.exists(fixture_absence_path):
                        call_command('loaddata', fixture_absence_path, verbosity=0)
                        from appschedule.models import AbsenceReason
                        absence_synced = AbsenceReason.objects.count()

                    favorites_synced = 0
                    if include_favorites:
                        fixture_favorites_path = os.path.join(
                            settings.BASE_DIR,
                            'apptransactions',
                            'fixtures',
                            'masters_transaction_favorite.json',
                        )
                        if os.path.exists(fixture_favorites_path):
                            with open(fixture_favorites_path, 'r', encoding='utf-8') as f:
                                favorites_fixture = json.load(f)
                            owner_id = getattr(request.user, 'pk', None)
                            cleaned_favorites = []
                            for item in favorites_fixture:
                                if item.get('model') != 'apptransactions.transactionfavorite':
                                    continue
                                fields = item.setdefault('fields', {})
                                if owner_id:
                                    fields['created_by'] = owner_id
                                cleaned_favorites.append(item)
                            if cleaned_favorites:
                                with tempfile.NamedTemporaryFile(
                                    mode='w', suffix='.json', delete=False, encoding='utf-8'
                                ) as tmp_fav:
                                    json.dump(cleaned_favorites, tmp_fav, indent=2, ensure_ascii=False)
                                    tmp_fav_path = tmp_fav.name
                                try:
                                    call_command('loaddata', tmp_fav_path, verbosity=0)
                                finally:
                                    try:
                                        os.unlink(tmp_fav_path)
                                    except OSError:
                                        pass
                                from apptransactions.models import TransactionFavorite
                                favorites_synced = TransactionFavorite.objects.filter(
                                    is_active=True
                                ).count()

                    # PartyType + PartyCategory (fixture aparte; no incluye Party)
                    party_types_synced = 0
                    party_categories_synced = 0
                    fixture_party_path = os.path.join(
                        settings.BASE_DIR,
                        'apptransactions',
                        'fixtures',
                        'masters_party.json',
                    )
                    if os.path.exists(fixture_party_path):
                        call_command('loaddata', fixture_party_path, verbosity=0)
                        from apptransactions.models import PartyCategory, PartyType
                        party_types_synced = PartyType.objects.count()
                        party_categories_synced = PartyCategory.objects.count()

                    if os.path.exists(fixture_productimage_path):
                        with open(fixture_productimage_path, 'r', encoding='utf-8') as f:
                            image_fixture = json.load(f)
                        cleaned_images = []
                        for item in image_fixture:
                            if item.get('model') != 'appinventory.productimage':
                                continue
                            fields = item.setdefault('fields', {})
                            fields.pop('assignment', None)
                            fields.pop('brand', None)
                            if not fields.get('product'):
                                continue
                            cleaned_images.append(item)
                        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as tmp_img:
                            json.dump(cleaned_images, tmp_img, indent=2, ensure_ascii=False)
                            tmp_img_path = tmp_img.name
                        call_command('loaddata', tmp_img_path, verbosity=0)
                        try:
                            os.unlink(tmp_img_path)
                        except OSError:
                            pass
                        images_synced = ProductImage.objects.count()
                    else:
                        images_synced = _sync_fixture_product_images()
                    
                    # Resetear secuencias de PostgreSQL para este schema
                    from django.db import connection
                    with connection.cursor() as cursor:
                        # Resetear secuencias para todas las tablas de inventario
                        tables = [
                            'appinventory_unitcategory',
                            'appinventory_unitofmeasure',
                            'appinventory_warehouse',
                            'appinventory_productcategory',
                            'appinventory_productbrand',
                            'appinventory_pricetype',
                            'appinventory_product',
                            'appinventory_productprice',
                            'appinventory_productimage',
                            'appschedule_absencereason',
                            'apptransactions_transactionfavorite',
                            'apptransactions_partytype',
                            'apptransactions_partycategory',
                        ]
                        for table in tables:
                            try:
                                cursor.execute(
                                    f"SELECT setval(pg_get_serial_sequence('{table}', 'id'), "
                                    f"(SELECT COALESCE(MAX(id), 1) FROM {table}));"
                                )
                            except Exception:
                                # Si la tabla no tiene secuencia o no existe, continuar
                                pass
                    
                    # Marcar como importado
                    tenant.seed_inventory_done = True
                    tenant.save(update_fields=['seed_inventory_done'])
                    
                    msg = 'Datos maestros de inventario importados correctamente.'
                    if images_synced:
                        msg += f' Imágenes de productos creadas: {images_synced}.'
                    if absence_synced:
                        msg += f' Absence reasons: {absence_synced}.'
                    if include_favorites:
                        msg += f' Transaction favorites: {favorites_synced}.'
                    if party_types_synced or party_categories_synced:
                        msg += (
                            f' Party types: {party_types_synced},'
                            f' party categories: {party_categories_synced}.'
                        )
                    return Response({
                        'success': True,
                        'message': msg,
                        'images_copied': images_copied,
                        'images_synced': images_synced,
                        'absence_reasons_synced': absence_synced,
                        'favorites_synced': favorites_synced,
                        'include_favorites': include_favorites,
                        'party_types_synced': party_types_synced,
                        'party_categories_synced': party_categories_synced,
                    })
                
                except Exception as e:
                    # Si hay error, la transacción se revierte automáticamente
                    # y seed_inventory_done permanece False
                    return Response(
                        {'error': f'Error al importar datos maestros: {str(e)}'},
                        status=status.HTTP_500_INTERNAL_SERVER_ERROR
                    )
                finally:
                    if tmp_fixture_path and os.path.exists(tmp_fixture_path):
                        try:
                            os.unlink(tmp_fixture_path)
                        except Exception:
                            pass
                    
        except Exception as e:
            return Response(
                {'error': f'Error en la importación: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

