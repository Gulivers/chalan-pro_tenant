# admin.py

from django.contrib import admin
from .models import (
    WorkPrice,
    WorkPriceCategoryAmount,
    Builder,
    BuilderCategoryAmount,
    Job,
    HouseModel,
    Contract,
    ContractDetails,
)

admin.site.site_header = "JobRhythm Administration"
admin.site.site_title = "JobRhythm Admin"
admin.site.index_title = "Welcome to the JobRhythm Admin Panel"


class WorkPriceCategoryAmountInline(admin.TabularInline):
    model = WorkPriceCategoryAmount
    extra = 0
    autocomplete_fields = ['category']


@admin.register(WorkPrice)
class WorkPriceAdmin(admin.ModelAdmin):
    list_display = ['name', 'unit_price']
    list_filter = ('builders',)
    search_fields = ['name']
    inlines = [WorkPriceCategoryAmountInline]


@admin.register(WorkPriceCategoryAmount)
class WorkPriceCategoryAmountAdmin(admin.ModelAdmin):
    list_display = ['work_price', 'category', 'amount']
    list_filter = ['category']
    search_fields = ['work_price__name', 'category__name']
    autocomplete_fields = ['work_price', 'category']


class BuilderCategoryAmountInline(admin.TabularInline):
    model = BuilderCategoryAmount
    extra = 0
    autocomplete_fields = ['category']


@admin.register(Builder)
class BuilderAdmin(admin.ModelAdmin):
    list_display = ['name', 'party', 'travel_price_amount']
    list_filter = ('jobs',)
    search_fields = ['name']
    inlines = [BuilderCategoryAmountInline]


@admin.register(BuilderCategoryAmount)
class BuilderCategoryAmountAdmin(admin.ModelAdmin):
    list_display = ['builder', 'category', 'amount']
    list_filter = ['category']
    search_fields = ['builder__name', 'category__name']
    autocomplete_fields = ['builder', 'category']


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ['name', 'builder']
    list_filter = ('builder',)
    search_fields = ['name', 'id']


@admin.register(HouseModel)
class HouseModelAdmin(admin.ModelAdmin):
    list_display = ['id', 'name']
    list_filter = ('jobs',)
    search_fields = ['name']


@admin.register(Contract)
class ContractAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'crew_category', 'counterparty_kind', 'doc_type',
        'builder', 'job', 'house_model', 'lot', 'sqft', 'address', 'total', 'date_created',
    ]
    list_filter = ['crew_category', 'counterparty_kind', 'doc_type', 'builder', 'job', 'date_created']
    search_fields = [
        'house_model__name', 'builder__name', 'job__name', 'address',
        'crew_category__name',
    ]
    autocomplete_fields = ['crew_category', 'crew', 'builder', 'job', 'house_model']


@admin.register(ContractDetails)
class ContractDetailsAdmin(admin.ModelAdmin):
    list_display = ['cdname', 'cdqty', 'cdamount', 'cdunit_price', 'cdwork_price']
    list_filter = ['cdwork_price']
    search_fields = ['cdname', 'cdwork_price__name']
