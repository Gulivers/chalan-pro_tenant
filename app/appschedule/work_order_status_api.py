"""
API for Work Order status catalog, progress, transitions, and Work Account rollup.

Operational UI will consume these endpoints from the Work Order Viewer later.
"""

from django.db.models import ProtectedError, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.permissions import IsAuthenticated, DjangoModelPermissions, BasePermission
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from appauth.authentication import TenantJWTAuthentication
from appschedule.models import (
    Event,
    WorkOrderProgressCheck,
    WorkOrderProgressItem,
    WorkOrderProgressTemplate,
    WorkOrderStatus,
    WorkOrderStatusHistory,
    WorkOrderTracking,
)
from appschedule.services.work_order_status import (
    ensure_initial_work_order_status,
    get_work_order_tracking,
    list_active_statuses,
    missing_progress_requirements,
    set_progress_check,
    suggest_material_delivered_from_transactions,
    transition_work_order_status,
    work_account_status_summary,
)
from apptransactions.models import WorkAccount


# ---------------------------------------------------------------------------
# Serializers
# ---------------------------------------------------------------------------


class WorkOrderStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkOrderStatus
        fields = [
            'id',
            'code',
            'name',
            'sequence',
            'is_initial',
            'is_terminal',
            'requires_inspection_ready',
            'requires_completion_ready',
            'is_active',
            'description',
        ]

    def create(self, validated_data):
        try:
            return super().create(validated_data)
        except Exception as exc:
            from django.core.exceptions import ValidationError as DjangoValidationError
            if isinstance(exc, DjangoValidationError):
                raise serializers.ValidationError(
                    getattr(exc, 'message_dict', None) or exc.messages
                ) from exc
            raise

    def update(self, instance, validated_data):
        try:
            return super().update(instance, validated_data)
        except Exception as exc:
            from django.core.exceptions import ValidationError as DjangoValidationError
            if isinstance(exc, DjangoValidationError):
                raise serializers.ValidationError(
                    getattr(exc, 'message_dict', None) or exc.messages
                ) from exc
            raise


class WorkOrderProgressItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkOrderProgressItem
        fields = [
            'id',
            'template',
            'code',
            'name',
            'sequence',
            'is_required_for_inspection',
            'is_required_for_completion',
            'is_informational',
            'is_active',
        ]

    def create(self, validated_data):
        try:
            return super().create(validated_data)
        except Exception as exc:
            from django.core.exceptions import ValidationError as DjangoValidationError
            if isinstance(exc, DjangoValidationError):
                raise serializers.ValidationError(
                    getattr(exc, 'message_dict', None) or exc.messages
                ) from exc
            raise

    def update(self, instance, validated_data):
        try:
            return super().update(instance, validated_data)
        except Exception as exc:
            from django.core.exceptions import ValidationError as DjangoValidationError
            if isinstance(exc, DjangoValidationError):
                raise serializers.ValidationError(
                    getattr(exc, 'message_dict', None) or exc.messages
                ) from exc
            raise


class WorkOrderProgressTemplateSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True, allow_null=True)
    items = WorkOrderProgressItemSerializer(many=True, read_only=True)

    class Meta:
        model = WorkOrderProgressTemplate
        fields = [
            'id',
            'name',
            'category',
            'category_name',
            'is_active',
            'is_expected_for_work_account',
            'description',
            'items',
        ]


class WorkOrderTrackingSerializer(serializers.ModelSerializer):
    status_code = serializers.CharField(source='current_status.code', read_only=True)
    status_name = serializers.CharField(source='current_status.name', read_only=True)
    status_sequence = serializers.IntegerField(source='current_status.sequence', read_only=True)
    is_terminal = serializers.BooleanField(source='current_status.is_terminal', read_only=True)
    requires_inspection_ready = serializers.BooleanField(
        source='current_status.requires_inspection_ready',
        read_only=True,
    )
    requires_completion_ready = serializers.BooleanField(
        source='current_status.requires_completion_ready',
        read_only=True,
    )
    changed_by_username = serializers.SerializerMethodField()
    allowed_statuses = serializers.SerializerMethodField()
    missing_for_inspection = serializers.SerializerMethodField()
    missing_for_completion = serializers.SerializerMethodField()

    class Meta:
        model = WorkOrderTracking
        fields = [
            'id',
            'event',
            'current_status',
            'status_code',
            'status_name',
            'status_sequence',
            'is_terminal',
            'requires_inspection_ready',
            'requires_completion_ready',
            'status_changed_at',
            'changed_by',
            'changed_by_username',
            'notes',
            'allowed_statuses',
            'missing_for_inspection',
            'missing_for_completion',
        ]

    def get_changed_by_username(self, obj):
        user = obj.changed_by
        return getattr(user, 'username', None) if user else None

    def get_allowed_statuses(self, obj):
        current_id = obj.current_status_id
        return WorkOrderStatusSerializer(
            [s for s in list_active_statuses() if s.id != current_id],
            many=True,
        ).data

    def _missing_payload(self, obj, *, for_inspection=False, for_completion=False):
        missing = missing_progress_requirements(
            obj.event,
            for_inspection=for_inspection,
            for_completion=for_completion,
        )
        return [
            {'id': item.id, 'code': item.code, 'name': item.name}
            for item in missing
        ]

    def get_missing_for_inspection(self, obj):
        return self._missing_payload(obj, for_inspection=True)

    def get_missing_for_completion(self, obj):
        return self._missing_payload(obj, for_completion=True)


class WorkOrderStatusHistorySerializer(serializers.ModelSerializer):
    from_status_code = serializers.CharField(
        source='from_status.code', read_only=True, allow_null=True,
    )
    from_status_name = serializers.CharField(
        source='from_status.name', read_only=True, allow_null=True,
    )
    to_status_code = serializers.CharField(source='to_status.code', read_only=True)
    to_status_name = serializers.CharField(source='to_status.name', read_only=True)
    changed_by_username = serializers.SerializerMethodField()

    class Meta:
        model = WorkOrderStatusHistory
        fields = [
            'id',
            'event',
            'from_status',
            'from_status_code',
            'from_status_name',
            'to_status',
            'to_status_code',
            'to_status_name',
            'changed_by',
            'changed_by_username',
            'changed_at',
            'notes',
        ]

    def get_changed_by_username(self, obj):
        user = obj.changed_by
        return getattr(user, 'username', None) if user else None


class WorkOrderProgressCheckSerializer(serializers.ModelSerializer):
    item_code = serializers.CharField(source='item.code', read_only=True)
    item_name = serializers.CharField(source='item.name', read_only=True)
    item_sequence = serializers.IntegerField(source='item.sequence', read_only=True)
    is_required_for_inspection = serializers.BooleanField(
        source='item.is_required_for_inspection', read_only=True,
    )
    is_required_for_completion = serializers.BooleanField(
        source='item.is_required_for_completion', read_only=True,
    )
    is_informational = serializers.BooleanField(
        source='item.is_informational', read_only=True,
    )
    completed_by_username = serializers.SerializerMethodField()

    class Meta:
        model = WorkOrderProgressCheck
        fields = [
            'id',
            'event',
            'item',
            'item_code',
            'item_name',
            'item_sequence',
            'is_required_for_inspection',
            'is_required_for_completion',
            'is_informational',
            'is_done',
            'completed_at',
            'completed_by',
            'completed_by_username',
            'notes',
            'source',
            'source_document',
        ]
        read_only_fields = [
            'event',
            'item',
            'completed_at',
            'completed_by',
            'source',
            'source_document',
        ]

    def get_completed_by_username(self, obj):
        user = obj.completed_by
        return getattr(user, 'username', None) if user else None


class WorkOrderTransitionSerializer(serializers.Serializer):
    status_code = serializers.CharField(max_length=64)
    notes = serializers.CharField(required=False, allow_blank=True, default='')


class WorkOrderProgressUpdateSerializer(serializers.Serializer):
    is_done = serializers.BooleanField()
    notes = serializers.CharField(required=False, allow_blank=True, default='')


# ---------------------------------------------------------------------------
# Permissions
# ---------------------------------------------------------------------------


class WorkOrderOpsPermission(BasePermission):
    """Read status/progress with view_event; transition/update with change_event."""

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        action = getattr(view, 'action', None) or getattr(view, 'ops_action', None)
        if action in (
            'status',
            'status_history',
            'progress',
            'material_suggestions',
            'retrieve',
            'list',
        ):
            return user.has_perm('appschedule.view_event')
        if action in ('transition_status', 'update_progress', 'partial_update', 'update'):
            return user.has_perm('appschedule.change_event')
        return False


# ---------------------------------------------------------------------------
# Catalog ViewSets (admin / configuration)
# ---------------------------------------------------------------------------


class WorkOrderStatusViewSet(viewsets.ModelViewSet):
    """
    CRUD catalog — tenant admin.

    GET/POST /api/work-order-statuses/
    """

    queryset = WorkOrderStatus.objects.all()
    serializer_class = WorkOrderStatusSerializer
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = [
        'is_active',
        'is_initial',
        'is_terminal',
        'requires_inspection_ready',
        'requires_completion_ready',
    ]

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError as exc:
            raise DRFValidationError(
                'This status is referenced by Work Orders or history and cannot '
                'be deleted. Set is_active=False instead.'
            ) from exc


class WorkOrderProgressTemplateViewSet(viewsets.ModelViewSet):
    queryset = (
        WorkOrderProgressTemplate.objects.select_related('category')
        .prefetch_related('items')
        .all()
    )
    serializer_class = WorkOrderProgressTemplateSerializer
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['category', 'is_active', 'is_expected_for_work_account']


class WorkOrderProgressItemViewSet(viewsets.ModelViewSet):
    queryset = WorkOrderProgressItem.objects.select_related('template').all()
    serializer_class = WorkOrderProgressItemSerializer
    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, DjangoModelPermissions]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = [
        'template',
        'is_active',
        'is_required_for_inspection',
        'is_required_for_completion',
        'is_informational',
    ]


# ---------------------------------------------------------------------------
# Per-Event operational endpoints
# ---------------------------------------------------------------------------


class WorkOrderEventStatusViewSet(viewsets.ViewSet):
    """
    Nested operational actions on a published Event (Work Order).

    GET  /api/events/<event_id>/work-order-status/
    POST /api/events/<event_id>/work-order-status/transition/
    GET  /api/events/<event_id>/work-order-status/history/
    GET  /api/events/<event_id>/work-order-progress/
    PATCH /api/events/<event_id>/work-order-progress/<check_id>/
    GET  /api/events/<event_id>/work-order-progress/material-suggestions/
    """

    authentication_classes = [TenantJWTAuthentication]
    permission_classes = [IsAuthenticated, WorkOrderOpsPermission]

    def _event(self, event_id):
        return get_object_or_404(
            Event.objects.select_related('crew__category', 'work_account'),
            pk=event_id,
        )

    def retrieve(self, request, event_id=None):
        self.ops_action = 'status'
        event = self._event(event_id)
        tracking = get_work_order_tracking(event)
        if tracking is None:
            tracking = ensure_initial_work_order_status(
                event=event,
                user=request.user,
            )
        if tracking is None:
            return Response(
                {
                    'detail': 'This event does not use Work Order status tracking.',
                    'is_absence': bool(event.is_absence),
                    'deleted': bool(event.deleted),
                },
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(WorkOrderTrackingSerializer(tracking).data)

    @action(detail=False, methods=['post'], url_path='transition')
    def transition_status(self, request, event_id=None):
        self.ops_action = 'transition_status'
        event = self._event(event_id)
        body = WorkOrderTransitionSerializer(data=request.data)
        body.is_valid(raise_exception=True)
        try:
            tracking = transition_work_order_status(
                event=event,
                status_code=body.validated_data['status_code'],
                notes=body.validated_data.get('notes', ''),
                user=request.user,
            )
        except DRFValidationError:
            raise
        return Response(WorkOrderTrackingSerializer(tracking).data)

    @action(detail=False, methods=['get'], url_path='history')
    def status_history(self, request, event_id=None):
        self.ops_action = 'status_history'
        event = self._event(event_id)
        qs = (
            WorkOrderStatusHistory.objects.filter(event=event)
            .select_related('from_status', 'to_status', 'changed_by')
            .order_by('changed_at', 'id')
        )
        return Response(WorkOrderStatusHistorySerializer(qs, many=True).data)

    @action(detail=False, methods=['get'], url_path='progress')
    def progress(self, request, event_id=None):
        self.ops_action = 'progress'
        event = self._event(event_id)
        ensure_initial_work_order_status(event=event, user=request.user)
        qs = (
            WorkOrderProgressCheck.objects.filter(event=event)
            .select_related('item', 'completed_by')
            .order_by('item__sequence', 'id')
        )
        return Response(WorkOrderProgressCheckSerializer(qs, many=True).data)

    @action(
        detail=False,
        methods=['patch'],
        url_path=r'progress/(?P<check_id>[0-9]+)',
    )
    def update_progress(self, request, event_id=None, check_id=None):
        self.ops_action = 'update_progress'
        event = self._event(event_id)
        check = get_object_or_404(
            WorkOrderProgressCheck.objects.select_related('item'),
            pk=check_id,
            event=event,
        )
        body = WorkOrderProgressUpdateSerializer(data=request.data)
        body.is_valid(raise_exception=True)
        check = set_progress_check(
            check=check,
            is_done=body.validated_data['is_done'],
            notes=body.validated_data.get('notes', ''),
            user=request.user,
        )
        return Response(WorkOrderProgressCheckSerializer(check).data)

    @action(detail=False, methods=['get'], url_path='progress/material-suggestions')
    def material_suggestions(self, request, event_id=None):
        self.ops_action = 'material_suggestions'
        event = self._event(event_id)
        return Response(suggest_material_delivered_from_transactions(event))


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def work_account_progress_view(request, work_account_id):
    """
    GET /api/work-accounts/<id>/work-order-progress/
    Derived overall project state from expected phases + Work Orders.
    """
    if not request.user.has_perm('apptransactions.view_workaccount'):
        # Fallback: allow schedule viewers to see rollup for WA they can reach.
        if not request.user.has_perm('appschedule.view_event'):
            return Response({'detail': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
    work_account = get_object_or_404(WorkAccount, pk=work_account_id)
    return Response(work_account_status_summary(work_account))


def build_work_order_status_monitor_data(
    *,
    search='',
    status_filter='',
    category_id=None,
    include_terminal=False,
    page=1,
    per_page=25,
    paginate=True,
):
    """
    Build grouped Work In Progress data ordered from the oldest non-terminal
    Work Order. Shared by the REST API and Django Admin report.
    """
    page = max(int(page or 1), 1)
    per_page = min(max(int(per_page or 25), 1), 100)
    search = (search or '').strip()
    status_filter = (status_filter or '').strip()

    qs = (
        Event.objects.filter(
            deleted=False,
            is_absence=False,
            work_account__isnull=False,
        )
        .select_related(
            'work_account',
            'work_account__builder',
            'work_account__job',
            'work_account__house_model',
            'crew',
            'crew__category',
            'work_order_tracking',
            'work_order_tracking__current_status',
        )
        .order_by('date', 'id')
    )

    if category_id:
        qs = qs.filter(crew__category_id=category_id)

    if search:
        for word in search.split():
            token = word.lstrip('#')
            q = (
                Q(work_account__title__icontains=word)
                | Q(work_account__lot__icontains=word)
                | Q(work_account__address__icontains=word)
                | Q(work_account__builder__name__icontains=word)
                | Q(work_account__job__name__icontains=word)
                | Q(work_account__house_model__name__icontains=word)
                | Q(crew__name__icontains=word)
                | Q(crew__category__name__icontains=word)
                | Q(title__icontains=word)
            )
            if token.isdigit():
                q |= Q(id=int(token)) | Q(work_account_id=int(token))
            qs = qs.filter(q)

    active_statuses = list(
        WorkOrderStatus.objects.filter(is_active=True).order_by('sequence', 'id')
    )
    default_initial = next((s for s in active_statuses if s.is_initial), None)
    if default_initial is None and active_statuses:
        default_initial = active_statuses[0]

    today = timezone.localdate()

    grouped = {}
    categories_seen = {}
    total_open_orders = 0
    total_terminal_orders = 0

    for event in qs:
        tracking = getattr(event, 'work_order_tracking', None)
        st = getattr(tracking, 'current_status', None) if tracking else None
        if st is None:
            st = default_initial

        st_code = st.code if st else 'scheduled'
        st_name = st.name if st else 'Scheduled'
        is_terminal = bool(st.is_terminal) if st else False

        cat = getattr(event.crew, 'category', None) if event.crew_id else None
        if cat:
            categories_seen[cat.id] = cat.name

        if status_filter and st_code != status_filter:
            continue

        if is_terminal:
            total_terminal_orders += 1
        else:
            total_open_orders += 1

        if is_terminal and not include_terminal:
            continue

        wa = event.work_account
        wa_id = wa.id
        group = grouped.get(wa_id)
        if group is None:
            group = {
                'work_account_id': wa_id,
                'title': wa.title or f'Work Account #{wa_id}',
                'builder_name': wa.builder.name if wa.builder_id else '',
                'community_name': wa.job.name if wa.job_id else '',
                'house_model_name': wa.house_model.name if wa.house_model_id else '',
                'lot': wa.lot or '',
                'address': wa.address or '',
                'oldest_open_date': None,
                '_oldest_open_id': None,
                '_oldest_any_date': None,
                '_oldest_any_id': None,
                'open_count': 0,
                'terminal_count': 0,
                'total_count': 0,
                'work_orders': [],
            }
            grouped[wa_id] = group

        days_open = None
        if not is_terminal and event.date:
            delta = (today - event.date).days
            days_open = max(delta, 0)

        updated_at = (
            tracking.status_changed_at.isoformat()
            if tracking and tracking.status_changed_at
            else (event.updated_at.isoformat() if event.updated_at else None)
        )

        group['work_orders'].append({
            'id': event.id,
            'date': event.date.isoformat() if event.date else None,
            'end_dt': event.end_dt.isoformat() if event.end_dt else None,
            'days_open': days_open,
            'category_id': cat.id if cat else None,
            'category_name': cat.name if cat else '',
            'crew_id': event.crew_id,
            'crew_title': event.crew.name if event.crew_id else '',
            'status_code': st_code,
            'status_name': st_name,
            'is_terminal': is_terminal,
            'status_updated_at': updated_at,
            # Reserved for future billing/receivables rollout per Work Order.
            'billed_amount': None,
            'pending_amount': None,
        })

        group['total_count'] += 1
        if is_terminal:
            group['terminal_count'] += 1
        else:
            group['open_count'] += 1
            if group['oldest_open_date'] is None or (
                event.date and event.date.isoformat() < group['oldest_open_date']
            ):
                group['oldest_open_date'] = event.date.isoformat() if event.date else None
                group['_oldest_open_id'] = event.id

        event_date_iso = event.date.isoformat() if event.date else None
        if group['_oldest_any_date'] is None or (
            event_date_iso and event_date_iso < group['_oldest_any_date']
        ):
            group['_oldest_any_date'] = event_date_iso
            group['_oldest_any_id'] = event.id

    groups_list = list(grouped.values())
    for g in groups_list:
        g['work_orders'].sort(
            key=lambda wo: (
                1 if wo['is_terminal'] else 0,
                wo['date'] or '9999-12-31',
                wo['id'],
            )
        )

    groups_list.sort(
        key=lambda g: (
            0 if g['oldest_open_date'] is not None else 1,
            g['oldest_open_date'] or g['_oldest_any_date'] or '9999-12-31',
            g['_oldest_open_id'] or g['_oldest_any_id'] or 0,
        )
    )

    total_accounts = len(groups_list)
    open_accounts = sum(1 for g in groups_list if g['open_count'] > 0)

    if paginate:
        start = (page - 1) * per_page
        end = start + per_page
        slice_groups = groups_list[start:end]
    else:
        slice_groups = groups_list

    page_items = []
    for g in slice_groups:
        item = {k: v for k, v in g.items() if not k.startswith('_')}
        page_items.append(item)

    from crewsapp.models import Category as CrewCategory
    all_categories = list(
        CrewCategory.objects.all().order_by('name').values('id', 'name')
    )

    return {
        'items': page_items,
        'totalAccounts': total_accounts,
        'page': page,
        'per_page': per_page,
        'stats': {
            'open_accounts': open_accounts,
            'open_orders': total_open_orders,
            'terminal_orders': total_terminal_orders,
        },
        'filters': {
            'statuses': [
                {
                    'code': s.code,
                    'name': s.name,
                    'is_terminal': s.is_terminal,
                }
                for s in active_statuses
            ],
            'categories': all_categories,
        },
    }


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def work_order_status_monitor_view(request):
    """
    GET /api/work-order-status-monitor/
    Admin status monitor of Work Orders grouped by Work Account.
    Ordered by the oldest non-terminal Work Order (date ASC, id ASC).
    """
    if not (
        request.user.has_perm('appschedule.view_event')
        or request.user.has_perm('appschedule.view_workorderstatus')
    ):
        return Response(
            {'detail': 'Permission denied.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    try:
        page = max(int(request.GET.get('page', 1) or 1), 1)
    except (TypeError, ValueError):
        page = 1
    try:
        per_page = min(max(int(request.GET.get('per_page', 25) or 25), 1), 100)
    except (TypeError, ValueError):
        per_page = 25

    include_terminal = str(
        request.GET.get('include_terminal', '0')
    ).strip().lower() in ('1', 'true', 'yes')
    status_filter = (request.GET.get('status') or '').strip()
    category_raw = (request.GET.get('category') or '').strip()
    search = (request.GET.get('search') or '').strip()

    category_id = None
    if category_raw:
        try:
            category_id = int(category_raw)
        except (TypeError, ValueError):
            category_id = None

    data = build_work_order_status_monitor_data(
        search=search,
        status_filter=status_filter,
        category_id=category_id,
        include_terminal=include_terminal,
        page=page,
        per_page=per_page,
    )
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def work_order_status_monitor_excel_view(request):
    """
    GET /api/work-order-status-monitor/excel/
    Export the filtered Work In Progress monitor to an .xlsx workbook.
    """
    if not (
        request.user.has_perm('appschedule.view_event')
        or request.user.has_perm('appschedule.view_workorderstatus')
    ):
        return Response(
            {'detail': 'Permission denied.'},
            status=status.HTTP_403_FORBIDDEN,
        )

    import io
    from django.http import HttpResponse
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill

    include_terminal = str(
        request.GET.get('include_terminal', '0')
    ).strip().lower() in ('1', 'true', 'yes')
    status_filter = (request.GET.get('status') or '').strip()
    category_raw = (request.GET.get('category') or '').strip()
    search = (request.GET.get('search') or '').strip()

    category_id = None
    if category_raw:
        try:
            category_id = int(category_raw)
        except (TypeError, ValueError):
            category_id = None

    data = build_work_order_status_monitor_data(
        search=search,
        status_filter=status_filter,
        category_id=category_id,
        include_terminal=include_terminal,
        paginate=False,
    )

    wb = Workbook()
    ws = wb.active
    ws.title = 'Work In Progress'

    headers = [
        'Work Account ID',
        'Work Account',
        'Builder',
        'Community',
        'Lot',
        'House Model',
        'Address',
        'Order #',
        'Category',
        'Crew',
        'Status',
        'Completed',
        'Date',
        'Age (Days)',
        'Updated',
    ]
    ws.append(headers)

    header_fill = PatternFill(start_color='1E3A8A', end_color='1E3A8A', fill_type='solid')
    header_font = Font(color='FFFFFF', bold=True)
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(vertical='center')

    for group in data['items']:
        for wo in group['work_orders']:
            updated_str = (wo['status_updated_at'] or '')[:10]
            ws.append([
                group['work_account_id'],
                group['title'],
                group['builder_name'],
                group['community_name'],
                group['lot'],
                group['house_model_name'],
                group['address'],
                wo['id'],
                wo['category_name'],
                wo['crew_title'],
                wo['status_name'],
                'Yes' if wo['is_terminal'] else 'No',
                wo['date'] or '',
                wo['days_open'] if wo['days_open'] is not None else '',
                updated_str,
            ])

    ws.freeze_panes = 'A2'
    ws.auto_filter.ref = ws.dimensions

    col_widths = [15, 28, 22, 22, 10, 18, 28, 10, 16, 18, 22, 11, 12, 11, 12]
    for idx, width in enumerate(col_widths, start=1):
        ws.column_dimensions[ws.cell(row=1, column=idx).column_letter].width = width

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)

    today_str = timezone.localdate().strftime('%Y%m%d')
    response = HttpResponse(
        buf.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    response['Content-Disposition'] = f'attachment; filename="work_in_progress_{today_str}.xlsx"'
    return response
