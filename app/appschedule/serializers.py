from datetime import timedelta
from django.db.models import Q
from django.contrib.auth.models import User
from django.db import IntegrityError            # oahp
import logging                                  # oahp
from rest_framework import serializers
from rest_framework.exceptions import ValidationError           # oahp
from rest_framework.validators import ValidationError, UniqueTogetherValidator  # oahp
from .models import (
    Event, EventDraft, EventNote, EventChatMessage,
    AbsenceReason,EventImage, WorkOrderStatus
)

logger = logging.getLogger("appschedule") 

class EventSerializer(serializers.ModelSerializer):
    """Serializer for events objects"""
    crew_title = serializers.SerializerMethodField()
    crew_category = serializers.SerializerMethodField()
    images = serializers.SerializerMethodField()
    work_account_title = serializers.SerializerMethodField()
    supervisor = serializers.SerializerMethodField()
    builder_name = serializers.SerializerMethodField()
    job_name = serializers.SerializerMethodField()
    house_model_name = serializers.SerializerMethodField()
    default_price_type_name = serializers.SerializerMethodField()
    work_order_status_code = serializers.SerializerMethodField()
    work_order_status_name = serializers.SerializerMethodField()
    work_order_status_is_terminal = serializers.SerializerMethodField()
    # Stable WOV contract aliases (Oleada 4)
    event_id = serializers.IntegerField(source='id', read_only=True)
    work_account_id = serializers.IntegerField(read_only=True, allow_null=True)
    phase = serializers.SerializerMethodField()
    status_code = serializers.SerializerMethodField()

    def _work_order_status(self, obj):
        """Effective Work Order status for display (read-only, no writes).

        Uses the tracking row when present; a published event without one
        is effectively at the initial status (the operational endpoint
        creates the tracking row lazily on first read).
        """
        tracking = getattr(obj, 'work_order_tracking', None)
        if tracking is not None:
            return tracking.current_status
        if not obj.pk or obj.is_absence or obj.deleted:
            return None
        if not hasattr(self, '_initial_work_order_status'):
            self._initial_work_order_status = (
                WorkOrderStatus.objects.filter(is_initial=True, is_active=True)
                .order_by('sequence', 'id')
                .first()
            )
        return self._initial_work_order_status

    def get_work_order_status_code(self, obj):
        status = self._work_order_status(obj)
        return status.code if status else None

    def get_work_order_status_name(self, obj):
        status = self._work_order_status(obj)
        return status.name if status else None

    def get_work_order_status_is_terminal(self, obj):
        status = self._work_order_status(obj)
        return bool(status and status.is_terminal)

    def get_crew_title(self, obj):
        return obj.crew.name
    
    def get_crew_category(self, obj):
        if obj.crew and obj.crew.category:
            return obj.crew.category.name
        return None

    def get_phase(self, obj):
        """Crew category / phase label for Work Order Viewer cards."""
        return self.get_crew_category(obj)

    def get_status_code(self, obj):
        return self.get_work_order_status_code(obj)

    def get_work_account_title(self, obj):
        if obj.work_account:
            return obj.work_account.title
        return None

    def get_supervisor(self, obj):
        job = obj.job or (obj.work_account.job if obj.work_account else None)
        if not job:
            return None
        usernames = (
            User.objects.filter(crews__jobs=job, is_active=True)
            .order_by("username")
            .distinct()
            .values_list("username", flat=True)
        )
        names = list(usernames)
        return ", ".join(names) if names else None

    def get_builder_name(self, obj):
        if obj.builder:
            return obj.builder.name
        if obj.work_account and obj.work_account.builder:
            return obj.work_account.builder.name
        return None

    def get_job_name(self, obj):
        if obj.job:
            return obj.job.name
        if obj.work_account and obj.work_account.job:
            return obj.work_account.job.name
        return None

    def get_house_model_name(self, obj):
        if obj.house_model:
            return obj.house_model.name
        if obj.work_account and obj.work_account.house_model:
            return obj.work_account.house_model.name
        return None

    def get_default_price_type_name(self, obj):
        if obj.work_account and obj.work_account.default_price_type:
            return obj.work_account.default_price_type.name
        return None

    def get_images(self, obj):
        images = obj.images.all()
        return EventImageSerializer(images, many=True, context=self.context).data

    class Meta:
        model = Event
        fields = '__all__'
        extra_fields = ['crew_title', 'crew_category', 'images']
        validators = [
            UniqueTogetherValidator(
                queryset=Event.objects.all(),
                fields=['crew', 'date', 'title'],
                message='Duplicate (crew, date, title) not allowed.'
            )
        ]

    #  atrapa Integridad en create/update y loggea
    def create(self, validated_data):
        try:
            return super().create(validated_data)
        except IntegrityError as e:
            logger.warning(
                "integrity_error_event_create crew=%s date=%s title=%s err=%s",
                validated_data.get('crew'),
                validated_data.get('date'),
                validated_data.get('title'),
                e
            )
            raise ValidationError({'non_field_errors': ['Duplicate (crew, date, title) not allowed.']})

    def update(self, instance, validated_data):
        try:
            return super().update(instance, validated_data)
        except IntegrityError as e:
            logger.warning(
                "integrity_error_event_update id=%s crew=%s date=%s title=%s err=%s",
                getattr(instance, 'id', None),
                validated_data.get('crew', getattr(instance, 'crew', None)),
                validated_data.get('date', getattr(instance, 'date', None)),
                validated_data.get('title', getattr(instance, 'title', None)),
                e
            )
            raise ValidationError({'non_field_errors': ['Duplicate (crew, date, title) not allowed.']})
        
        
class EventDraftSerializer(serializers.ModelSerializer):
    """Serializer for events draft objects"""

    crew_title = serializers.SerializerMethodField()
    work_account_title = serializers.SerializerMethodField()

    def get_crew_title(self, obj):
        return obj.crew.name
    
    def get_work_account_title(self, obj):
        if obj.work_account:
            return obj.work_account.title
        return None

    class Meta:
        model = EventDraft
        fields = '__all__'
        extra_kwargs = {
            'end_dt': {'required': False, 'allow_null': True},
            'title': {'required': True, 'allow_null': False, 'allow_blank': False},
        }

    def create(self, validated_data):
        date = validated_data.get('date')
        end_dt = validated_data.get('end_dt')
        if date:
            if not end_dt or end_dt <= date:
                validated_data['end_dt'] = date + timedelta(days=1)

        return super().create(validated_data)


    def validate(self, data):
        is_absence = data.get('is_absence', getattr(self.instance, 'is_absence', False))
        if is_absence:
            return data
        
        # Tomar valores del instance si no están en data (caso PATCH parcial)
        work_account = data.get('work_account', getattr(self.instance, 'work_account', None))
        
        # Si viene work_account, extraer sus datos para la validación
        # (los campos se sincronizarán automáticamente en el save() del modelo)
        if work_account:
            lot = work_account.lot
            address = work_account.address
            job = work_account.job
        else:
            # Fallback a campos individuales (compatibilidad con código legacy)
            lot = data.get('lot', getattr(self.instance, 'lot', None))
            address = data.get('address', getattr(self.instance, 'address', None))
            job = data.get('job', getattr(self.instance, 'job', None))
        
        crew = data.get('crew', getattr(self.instance, 'crew', None))
        event = data.get('event', getattr(self.instance, 'event', None))
        event_id = event.pk if event else None
        start_at = data.get('date', getattr(self.instance, 'date', None))
        end_at = data.get('end_dt', getattr(self.instance, 'end_dt', None))

        if not crew:
            raise ValidationError("Crew is required")

        category = crew.category

        if start_at and (not end_at or end_at <= start_at):
            end_at = start_at + timedelta(days=1)
            data['end_dt'] = end_at

        # Validar que se haya proporcionado work_account o al menos job/lot/address
        if not work_account and not (lot or address or job):
            raise ValidationError("Work Account or Address/Lot/Job must be provided")

        # Validación de duplicados usando lot o address
        qs_ed = EventDraft.objects.filter(crew__category=category)
        qs_e = Event.objects.filter(crew__category=category, deleted=False)

        if lot:
            qs_ed = qs_ed.filter(job=job, lot=lot)
            qs_e = qs_e.filter(job=job, lot=lot)
        elif address:
            qs_ed = qs_ed.filter(address=address)
            qs_e = qs_e.filter(address=address)

        if self.instance:
            qs_ed = qs_ed.exclude(pk=self.instance.pk)
        if event_id:
            qs_ed = qs_ed.exclude(event_id=event_id)
            qs_e = qs_e.exclude(pk=event_id)

        if qs_ed.exists() or qs_e.exists():
            raise ValidationError("Duplicate Event Detected")

        return data


class EventNoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = EventNote
        fields = ['notes', 'updated_at', 'updated_by', 'work_account', 'event']
        read_only_fields = ['updated_at', 'updated_by', 'event']

    def validate_notes(self, value):
        from appschedule.note_html import sanitize_note_html
        return sanitize_note_html(value)

    def to_representation(self, instance):
        from appschedule.note_html import sanitize_note_html
        data = super().to_representation(instance)
        if data.get('notes'):
            data['notes'] = sanitize_note_html(data['notes'])
        return data

    def create(self, validated_data):
        event = validated_data.pop('event', None)
        work_account = validated_data.pop('work_account', None)
        if not event:
            raise serializers.ValidationError({'event': 'event is required'})
        if not work_account:
            work_account = getattr(event, 'work_account', None)
        validated_data['updated_by'] = self.context['request'].user
        try:
            event_note, _created = EventNote.objects.update_or_create(
                event=event,
                defaults={
                    **validated_data,
                    'work_account': work_account,
                },
            )
            return event_note
        except Exception as e:
            raise serializers.ValidationError(f"Error creating EventNote: {e}")

    def update(self, instance, validated_data):
        validated_data.pop('event', None)
        validated_data['updated_by'] = self.context['request'].user
        if 'work_account' not in validated_data and instance.event_id:
            wa = getattr(instance.event, 'work_account', None)
            if wa and not instance.work_account_id:
                validated_data['work_account'] = wa
        return super().update(instance, validated_data)

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username']


class EventChatMessageSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)

    class Meta:
        model = EventChatMessage
        fields = ['id', 'event', 'work_account', 'author', 'message', 'timestamp']
        read_only_fields = ['id', 'timestamp', 'author']
        extra_kwargs = {'event': {'write_only': True}, 'work_account': {'write_only': True}}

    def create(self, validated_data):
        event = validated_data.pop('event', None)
        work_account = validated_data.pop('work_account', None)
        author = self.context['request'].user
        return EventChatMessage.objects.create(event=event, work_account=work_account, author=author, **validated_data)
    
class AbsenceReasonSerializer(serializers.ModelSerializer):
    class Meta:
        model = AbsenceReason
        fields = ['id', 'name', 'description', 'is_active']


class EventImageSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    file_name = serializers.SerializerMethodField()
    file_ext = serializers.SerializerMethodField()
    is_image = serializers.SerializerMethodField()

    class Meta:
        model = EventImage
        fields = [
            'id',
            'event',
            'work_account',
            'image',
            'image_url',
            'file_name',
            'file_ext',
            'is_image',
            'uploaded_at',
            'uploaded_by',
        ]
        read_only_fields = [
            'id',
            'uploaded_at',
            'uploaded_by',
            'image_url',
            'file_name',
            'file_ext',
            'is_image',
        ]
        extra_kwargs = {
            # Prefer signed image_url in the SPA; avoid unsigned /media/... absolute URLs.
            'image': {'write_only': True},
        }

    def _stored_basename(self, obj):
        if not obj.image or not obj.image.name:
            return ''
        import os

        return os.path.basename(obj.image.name)

    def get_image_url(self, obj):
        if not obj.image:
            return None
        from project.media_access import build_signed_media_url

        return build_signed_media_url(self.context.get('request'), obj.image)

    def get_file_name(self, obj):
        return self._stored_basename(obj) or None

    def get_file_ext(self, obj):
        import os

        name = self._stored_basename(obj)
        if not name:
            return ''
        return os.path.splitext(name)[1].lstrip('.').lower()

    def get_is_image(self, obj):
        from project.media_access import ALLOWED_IMAGE_EXTENSIONS

        ext = self.get_file_ext(obj)
        return bool(ext) and f'.{ext}' in ALLOWED_IMAGE_EXTENSIONS
