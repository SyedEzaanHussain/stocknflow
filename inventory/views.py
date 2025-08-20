from django.shortcuts import render
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils.dateparse import parse_date
from django.contrib import messages
from decimal import Decimal

from .models import Product, StockTransaction


def inventory_changes(request):
    """Show all inventory changes (stock transactions) with filters and pagination."""
    # Filters
    search_query = request.GET.get('search', '').strip()
    product_filter = request.GET.get('product', '').strip()
    movement_filter = request.GET.get('movement', '').strip()  # 'in' or 'out'
    start_date = request.GET.get('start', '').strip()
    end_date = request.GET.get('end', '').strip()

    transactions = StockTransaction.objects.select_related('product').order_by('-date')

    if search_query:
        transactions = transactions.filter(
            Q(product__name__icontains=search_query) |
            Q(note__icontains=search_query)
        )

    if product_filter:
        transactions = transactions.filter(product_id=product_filter)

    if movement_filter in ('in', 'out'):
        transactions = transactions.filter(movement_type=movement_filter)

    if start_date:
        parsed = parse_date(start_date)
        if parsed:
            transactions = transactions.filter(date__date__gte=parsed)

    if end_date:
        parsed = parse_date(end_date)
        if parsed:
            transactions = transactions.filter(date__date__lte=parsed)

    paginator = Paginator(transactions, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    products = Product.objects.all().order_by('name')

    context = {
        'transactions': page_obj,
        'products': products,
        'search_query': search_query,
        'product_filter': product_filter,
        'movement_filter': movement_filter,
        'start_date': start_date,
        'end_date': end_date,
        'total_transactions': transactions.count(),
    }
    return render(request, 'inventory/changes.html', context)


def product_stock(request):
    """List products with current stock and highlight low stock materials."""
    search_query = request.GET.get('search', '').strip()
    type_filter = request.GET.get('type', 'raw').strip()  # default to materials
    threshold_param = request.GET.get('threshold', '').strip()
    try:
        low_threshold = int(threshold_param) if threshold_param else 5
    except ValueError:
        low_threshold = 5

    products = Product.objects.all().order_by('name')
    if type_filter in ('raw', 'finished'):
        products = products.filter(type=type_filter)

    if search_query:
        products = products.filter(name__icontains=search_query)

    # Low stock filter set
    low_products = products.filter(current_stock__lte=low_threshold)

    if low_products.exists():
        names = ", ".join(low_products.values_list('name', flat=True)[:3])
        more = low_products.count() - min(3, low_products.count())
        suffix = f" and {more} more" if more > 0 else ""
        messages.warning(request, f"Low stock: {names}{suffix} (≤ {low_threshold})")

    paginator = Paginator(products, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'products': page_obj,
        'search_query': search_query,
        'type_filter': type_filter,
        'low_threshold': low_threshold,
        'total_products': products.count(),
        'low_count': low_products.count(),
    }
    return render(request, 'inventory/stock.html', context)


def product_create(request):
    """Create a new Product without using admin. Supports ?next= redirect."""
    next_url = request.GET.get('next') or request.POST.get('next') or ''
    if request.method == 'POST':
        name = (request.POST.get('name') or '').strip()
        description = (request.POST.get('description') or '').strip()
        type_value = (request.POST.get('type') or '').strip()
        price_raw = (request.POST.get('price') or '').strip()
        stock_raw = (request.POST.get('current_stock') or '').strip()

        # Validate
        errors = []
        if not name:
            errors.append('Name is required.')
        if type_value not in ('raw', 'finished'):
            errors.append('Type must be Raw or Finished.')
        try:
            price = Decimal(price_raw or '0')
            if price < 0:
                errors.append('Price cannot be negative.')
        except Exception:
            errors.append('Price must be a number.')
            price = Decimal('0')
        try:
            current_stock = int(stock_raw or '0')
            if current_stock < 0:
                errors.append('Stock cannot be negative.')
        except Exception:
            errors.append('Stock must be an integer.')
            current_stock = 0

        if errors:
            for e in errors:
                messages.error(request, e)
            return render(request, 'inventory/product_form.html', {
                'next': next_url,
                'form': {
                    'name': name,
                    'description': description,
                    'type': type_value,
                    'price': price_raw,
                    'current_stock': stock_raw,
                }
            })

        product = Product.objects.create(
            name=name,
            description=description,
            type=type_value,
            price=price,
            current_stock=current_stock,
        )
        messages.success(request, f"Product '{product.name}' created successfully.")
        return render(request, 'inventory/product_success.html', {
            'next': next_url,
            'product': product,
        })

    return render(request, 'inventory/product_form.html', {'next': next_url})


def inventorypage(request):
    """Redirect root inventory page to changes list for convenience."""
    return inventory_changes(request)

    
