from decimal import Decimal
from datetime import timedelta

from django.shortcuts import render
from django.utils import timezone
from django.db.models import Sum, F, ExpressionWrapper, DecimalField

from sales.models import Sale
from purchases.models import Purchase
from inventory.models import Product


def dashboard(request):
    now = timezone.now()
    today = now.date()

    # Sales metrics
    sales_today = (
        Sale.objects.filter(date__date=today).aggregate(total=Sum('total_amount'))['total']
        or Decimal('0.00')
    )
    sales_month = (
        Sale.objects.filter(date__year=today.year, date__month=today.month)
        .aggregate(total=Sum('total_amount'))['total']
        or Decimal('0.00')
    )

    # Receivables (outstanding sales)
    receivables_total = (
        Sale.objects.filter(received_amount__lt=F('total_amount'))
        .aggregate(total=Sum(F('total_amount') - F('received_amount')))['total']
        or Decimal('0.00')
    )
    receivables_count = Sale.objects.filter(received_amount__lt=F('total_amount')).count()

    # Payables (outstanding purchases)
    payables_total = (
        Purchase.objects.filter(paid_amount__lt=F('total_amount'))
        .aggregate(total=Sum(F('total_amount') - F('paid_amount')))['total']
        or Decimal('0.00')
    )
    payables_count = Purchase.objects.filter(paid_amount__lt=F('total_amount')).count()

    # Inventory value (sum of current_stock * price)
    value_expr = ExpressionWrapper(
        F('current_stock') * F('price'),
        output_field=DecimalField(max_digits=14, decimal_places=2)
    )
    inventory_value = Product.objects.aggregate(total=Sum(value_expr))['total'] or Decimal('0.00')

    # Low stock alerts
    low_threshold = 5
    low_stock_qs = Product.objects.filter(current_stock__lte=low_threshold).order_by('current_stock', 'name')
    low_stock_count = low_stock_qs.count()
    low_stock_preview = list(low_stock_qs.values('id', 'name', 'current_stock', 'type')[:5])

    # Overdue logic (simple: > 30 days old and still unpaid)
    overdue_days = 30
    cutoff = today - timedelta(days=overdue_days)
    overdue_receivables = Sale.objects.filter(date__date__lte=cutoff, received_amount__lt=F('total_amount')).count()
    overdue_payables = Purchase.objects.filter(date__date__lte=cutoff, paid_amount__lt=F('total_amount')).count()

    context = {
        'sales_today': sales_today,
        'sales_month': sales_month,
        'inventory_value': inventory_value,
        'receivables_total': receivables_total,
        'receivables_count': receivables_count,
        'payables_total': payables_total,
        'payables_count': payables_count,
        'low_stock_count': low_stock_count,
        'low_stock_preview': low_stock_preview,
        'low_threshold': low_threshold,
        'overdue_receivables': overdue_receivables,
        'overdue_payables': overdue_payables,
        'overdue_days': overdue_days,
    }
    return render(request, 'home/dashboard.html', context)
