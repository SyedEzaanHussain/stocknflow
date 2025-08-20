from django.contrib import admin
from .models import Vendor, Recipe, RecipeIngredient, Production, VendorWork, VendorWorkItem


@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = ['name', 'contact_person', 'phone', 'specialization', 'is_active', 'created_at']
    list_filter = ['is_active', 'specialization', 'created_at']
    search_fields = ['name', 'contact_person', 'phone', 'email']
    ordering = ['name']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'contact_person', 'phone', 'email', 'address')
        }),
        ('Specialization', {
            'fields': ('specialization', 'is_active')
        }),
    )
    
    readonly_fields = ['created_at']


class RecipeIngredientInline(admin.TabularInline):
    model = RecipeIngredient
    extra = 1
    fields = ['raw_material', 'quantity_needed']


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ['name', 'finished_product', 'quantity_produced', 'labor_cost', 'total_cost_per_unit', 'is_active']
    list_filter = ['is_active', 'finished_product', 'created_at']
    search_fields = ['name', 'finished_product__name']
    ordering = ['name']
    
    fieldsets = (
        ('Recipe Information', {
            'fields': ('name', 'finished_product', 'quantity_produced', 'labor_cost', 'is_active')
        }),
    )
    
    inlines = [RecipeIngredientInline]
    readonly_fields = ['created_at']


@admin.register(Production)
class ProductionAdmin(admin.ModelAdmin):
    list_display = ['recipe', 'quantity_made', 'total_cost', 'date']
    list_filter = ['date', 'recipe']
    search_fields = ['recipe__name', 'notes']
    ordering = ['-date']
    
    fieldsets = (
        ('Production Details', {
            'fields': ('recipe', 'quantity_made', 'total_cost', 'date', 'notes')
        }),
    )


class VendorWorkItemInline(admin.TabularInline):
    model = VendorWorkItem
    extra = 1
    fields = ['product', 'quantity', 'item_type']


@admin.register(VendorWork)
class VendorWorkAdmin(admin.ModelAdmin):
    list_display = ['vendor', 'work_description', 'status', 'date_given', 'expected_completion', 'work_cost', 'total_materials_given', 'total_products_received']
    list_filter = ['status', 'vendor', 'date_given', 'date_received']
    search_fields = ['vendor__name', 'work_description', 'notes']
    ordering = ['-date_given']
    
    fieldsets = (
        ('Work Information', {
            'fields': ('vendor', 'work_description', 'status', 'work_cost', 'notes')
        }),
        ('Dates', {
            'fields': ('date_given', 'expected_completion', 'date_received')
        }),
    )
    
    inlines = [VendorWorkItemInline]
    readonly_fields = ['date_given', 'date_received']
    
    def total_materials_given(self, obj):
        return f"${obj.total_materials_given}"
    total_materials_given.short_description = 'Materials Value'
    
    def total_products_received(self, obj):
        return f"${obj.total_products_received}"
    total_products_received.short_description = 'Products Value'


@admin.register(VendorWorkItem)
class VendorWorkItemAdmin(admin.ModelAdmin):
    list_display = ['vendor_work', 'product', 'quantity', 'item_type', 'total_value']
    list_filter = ['item_type', 'product', 'vendor_work__vendor']
    search_fields = ['product__name', 'vendor_work__work_description']
    ordering = ['-vendor_work__date_given']
    
    fieldsets = (
        ('Item Information', {
            'fields': ('vendor_work', 'product', 'quantity', 'item_type')
        }),
    )
    
    def total_value(self, obj):
        return f"${obj.total_value}"
    total_value.short_description = 'Total Value' 
