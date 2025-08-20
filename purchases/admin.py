from django.contrib import admin
from django.utils.html import format_html
from .models import Supplier, Purchase, PurchaseItem


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ['name', 'contact_person', 'phone', 'balance_owed', 'formatted_balance']
    list_filter = ['name']
    search_fields = ['name', 'contact_person', 'phone']
    ordering = ['name']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'contact_person', 'phone')
        }),
        ('Address', {
            'fields': ('address',),
            'classes': ('collapse',)
        }),
        ('Financial', {
            'fields': ('balance_owed',),
            'classes': ('collapse',)
        }),
    )
    
    def formatted_balance(self, obj):
        if obj.balance_owed > 0:
            return format_html('<span style="color: red;">${}</span>', obj.balance_owed)
        elif obj.balance_owed < 0:
            return format_html('<span style="color: green;">${}</span>', abs(obj.balance_owed))
        else:
            return format_html('<span style="color: gray;">$0.00</span>')
    formatted_balance.short_description = 'Balance'


class PurchaseItemInline(admin.TabularInline):
    model = PurchaseItem
    extra = 1
    fields = ['product', 'quantity', 'unit_price', 'total_price']
    readonly_fields = ['total_price']


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = ['id', 'supplier', 'date', 'total_amount', 'paid_amount', 'remaining_amount', 'status', 'payment_status']
    list_filter = ['received', 'date', 'supplier']
    search_fields = ['supplier__name', 'invoice_number', 'notes']
    ordering = ['-date']
    readonly_fields = ['total_amount', 'remaining_amount']
    
    fieldsets = (
        ('Purchase Information', {
            'fields': ('supplier', 'date', 'invoice_number', 'notes')
        }),
        ('Financial', {
            'fields': ('total_amount', 'paid_amount', 'remaining_amount')
        }),
        ('Status', {
            'fields': ('received',)
        }),
    )
    
    inlines = [PurchaseItemInline]
    
    def status(self, obj):
        if obj.received:
            return format_html('<span style="color: green;">✅ Received</span>')
        else:
            return format_html('<span style="color: orange;">⏳ Pending</span>')
    status.short_description = 'Goods Status'
    
    def payment_status(self, obj):
        if obj.paid_amount >= obj.total_amount:
            return format_html('<span style="color: green;">💰 Paid</span>')
        elif obj.paid_amount > 0:
            return format_html('<span style="color: blue;">💳 Partially Paid</span>')
        else:
            return format_html('<span style="color: red;">💸 Unpaid</span>')
    payment_status.short_description = 'Payment Status'
    
    def remaining_amount(self, obj):
        return obj.remaining_amount
    remaining_amount.short_description = 'Still Owed'


@admin.register(PurchaseItem)
class PurchaseItemAdmin(admin.ModelAdmin):
    list_display = ['purchase', 'product', 'quantity', 'unit_price', 'total_price']
    list_filter = ['purchase__supplier', 'product']
    search_fields = ['purchase__supplier__name', 'product__name']
    ordering = ['-purchase__date']
    readonly_fields = ['total_price']






