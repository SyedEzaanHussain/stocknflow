from django.contrib import admin
from django.utils.html import format_html
from .models import Customer, Sale, SaleItem


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone', 'balance_due', 'formatted_balance']
    list_filter = ['name']
    search_fields = ['name', 'phone']
    ordering = ['name']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'phone')
        }),
        ('Address', {
            'fields': ('address',),
            'classes': ('collapse',)
        }),
        ('Financial', {
            'fields': ('balance_due',),
            'classes': ('collapse',)
        }),
    )
    
    def formatted_balance(self, obj):
        if obj.balance_due > 0:
            return format_html('<span style="color: red;">${}</span>', obj.balance_due)
        elif obj.balance_due < 0:
            return format_html('<span style="color: green;">${}</span>', abs(obj.balance_due))
        else:
            return format_html('<span style="color: gray;">$0.00</span>')
    formatted_balance.short_description = 'Balance Due'


class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 1
    fields = ['product', 'quantity', 'unit_price', 'total_price']
    readonly_fields = ['total_price']


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer', 'date', 'total_amount', 'received_amount', 'remaining_amount', 'status', 'payment_status']
    list_filter = ['delivered', 'date', 'customer']
    search_fields = ['customer__name', 'invoice_number', 'notes']
    ordering = ['-date']
    readonly_fields = ['total_amount', 'remaining_amount']
    
    fieldsets = (
        ('Sale Information', {
            'fields': ('customer', 'date', 'invoice_number', 'notes')
        }),
        ('Financial', {
            'fields': ('total_amount', 'received_amount', 'remaining_amount')
        }),
        ('Status', {
            'fields': ('delivered',)
        }),
    )
    
    inlines = [SaleItemInline]
    
    def status(self, obj):
        if obj.delivered:
            return format_html('<span style="color: green;">✅ Delivered</span>')
        else:
            return format_html('<span style="color: orange;">⏳ Pending</span>')
    status.short_description = 'Delivery Status'
    
    def payment_status(self, obj):
        if obj.received_amount >= obj.total_amount:
            return format_html('<span style="color: green;">💰 Paid</span>')
        elif obj.received_amount > 0:
            return format_html('<span style="color: blue;">💳 Partially Paid</span>')
        else:
            return format_html('<span style="color: red;">💸 Unpaid</span>')
    payment_status.short_description = 'Payment Status'
    
    def remaining_amount(self, obj):
        return obj.remaining_amount
    remaining_amount.short_description = 'Still Owed'


@admin.register(SaleItem)
class SaleItemAdmin(admin.ModelAdmin):
    list_display = ['sale', 'product', 'quantity', 'unit_price', 'total_price']
    list_filter = ['sale__customer', 'product']
    search_fields = ['sale__customer__name', 'product__name']
    ordering = ['-sale__date']
    readonly_fields = ['total_price']

