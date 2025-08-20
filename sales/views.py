from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from decimal import Decimal
from django.views.decorators.http import require_POST
from django.urls import reverse
from django.core.paginator import Paginator
from django.db.models import Q, F

from .models import Customer, Sale, SaleItem
from inventory.models import Product


def customer_create(request):
    next_url = request.GET.get('next') or request.POST.get('next') or ''
    if request.method == 'POST':
        name = (request.POST.get('name') or '').strip()
        phone = (request.POST.get('phone') or '').strip()
        address = (request.POST.get('address') or '').strip()
        if not name:
            messages.error(request, 'Name is required.')
            return render(request, 'sales/customer_form.html', {
                'next': next_url,
                'form': {'name': name, 'phone': phone, 'address': address}
            })
        customer = Customer.objects.create(name=name, phone=phone, address=address)
        messages.success(request, f"Customer '{customer.name}' created.")
        return render(request, 'sales/customer_success.html', {
            'next': next_url,
            'customer': customer
        })
    return render(request, 'sales/customer_form.html', {'next': next_url})


def sale_view(request):
    """
    Simple sale creation for non-accountants.
    Just record what you sold, to whom, and update inventory.
    """
    if request.method == 'POST':
        try:
            customer = Customer.objects.get(id=request.POST['customer_id'])
        except Customer.DoesNotExist:
            messages.error(request, "Please select a valid customer.")
            return redirect('sales:sale_list')

        # Get basic sale info
        invoice_number = request.POST.get('invoice', '').strip()
        notes = request.POST.get('notes', '').strip()
        received_amount = Decimal(request.POST.get('received', '0') or '0')
        
        # Get items
        items_data = []
        item_count = int(request.POST.get('item_count', 0))
        
        if item_count == 0:
            messages.error(request, "Please add at least one item to the sale.")
            return redirect('sales:sale_list')

        total_amount = Decimal('0.00')
        
        for i in range(item_count):
            try:
                product = Product.objects.get(id=request.POST[f'product_{i}'])
                quantity = Decimal(request.POST[f'qty_{i}'])
                unit_price = Decimal(request.POST[f'price_{i}'])
                
                if quantity <= 0:
                    messages.error(request, f"Quantity for {product.name} must be greater than 0.")
                    return redirect('sales:sale_list')
                
                if unit_price < 0:
                    messages.error(request, f"Price for {product.name} cannot be negative.")
                    return redirect('sales:sale_list')
                
                # Check stock availability
                if product.current_stock < int(quantity):
                    messages.error(request, f"Insufficient stock for {product.name}. Available: {product.current_stock}, Required: {int(quantity)}")
                    return redirect('sales:sale_list')
                
                item_total = quantity * unit_price
                total_amount += item_total
                
                items_data.append({
                    'product': product,
                    'quantity': quantity,
                    'unit_price': unit_price
                })
                
            except (Product.DoesNotExist, ValueError, TypeError) as exc:
                messages.error(request, f"Invalid data for item {i+1}. Please check all fields.")
                return redirect('sales:sale_list')

        # Create sale
        try:
            sale = Sale.objects.create(
                customer=customer,
                total_amount=total_amount,
                received_amount=received_amount,
                invoice_number=invoice_number,
                notes=notes
            )
            
            # Create sale items
            for item_data in items_data:
                SaleItem.objects.create(
                    sale=sale,
                    product=item_data['product'],
                    quantity=item_data['quantity'],
                    unit_price=item_data['unit_price']
                )
            
            # Auto-deliver goods if checkbox is checked
            deliver_now = request.POST.get('deliver_now') == 'on'
            if deliver_now:
                try:
                    sale.deliver()
                    messages.success(request, f"Sale #{sale.pk} created and goods delivered! Inventory updated.")
                except Exception as exc:
                    messages.warning(request, f"Sale #{sale.pk} created but could not deliver goods: {exc}")
            else:
                messages.success(request, f"Sale #{sale.pk} created successfully! Don't forget to deliver the goods when ready.")
            
            return redirect('sales:detail', pk=sale.pk)
            
        except Exception as exc:
            messages.error(request, f"Could not create sale: {exc}")
            return redirect('sales:sale_list')

    customers = Customer.objects.all().order_by('name')
    products = Product.objects.all().order_by('name')
    
    if not customers.exists():
        messages.warning(request, "No customers found. Please add customers first.")
    
    if not products.exists():
        messages.warning(request, "No products found. Please add products first.")
    
    return render(request, 'sales/index.html', {
        'customers': customers,
        'products': products
    })


def sale_list(request):
    """Show all sales with pagination and search."""
    # Get search parameters
    search_query = request.GET.get('search', '')
    customer_filter = request.GET.get('customer', '')
    status_filter = request.GET.get('status', '')
    
    # Start with all sales
    sales = Sale.objects.all().order_by('-date')
    
    # Apply search filters
    if search_query:
        sales = sales.filter(
            Q(customer__name__icontains=search_query) |
            Q(invoice_number__icontains=search_query) |
            Q(notes__icontains=search_query)
        )
    
    if customer_filter:
        sales = sales.filter(customer_id=customer_filter)
    
    if status_filter:
        if status_filter == 'delivered':
            sales = sales.filter(delivered=True)
        elif status_filter == 'pending':
            sales = sales.filter(delivered=False)
        elif status_filter == 'paid':
            sales = sales.filter(received_amount__gte=F('total_amount'))
        elif status_filter == 'unpaid':
            sales = sales.filter(received_amount__lt=F('total_amount'))
    
    # Pagination
    paginator = Paginator(sales, 12)  # Show 12 sales per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get customers for filter dropdown
    customers = Customer.objects.all().order_by('name')
    
    context = {
        'sales': page_obj,
        'customers': customers,
        'search_query': search_query,
        'customer_filter': customer_filter,
        'status_filter': status_filter,
        'total_sales': sales.count(),
    }
    
    return render(request, 'sales/list.html', context)


def sale_detail(request, pk):
    """Show sale details with simple status."""
    sale = get_object_or_404(Sale, pk=pk)
    items = sale.items.all()
    
    # Calculate simple status
    status = "Delivered" if sale.delivered else "Pending"
    payment_status = "Paid" if sale.received_amount >= sale.total_amount else "Partially Paid" if sale.received_amount > 0 else "Unpaid"
    
    return render(request, 'sales/detail.html', {
        'sale': sale, 
        'items': items,
        'status': status,
        'payment_status': payment_status
    })


@require_POST
def deliver_sale_view(request, pk):
    """Simple goods delivery - just update inventory."""
    sale = get_object_or_404(Sale, pk=pk)
    
    if sale.delivered:
        messages.warning(request, "These goods have already been delivered.")
        return redirect('sales:detail', pk=pk)
    
    try:
        # Check if sale has items
        items = sale.items.all()
        if not items.exists():
            messages.error(request, "Cannot deliver sale with no items.")
            return redirect('sales:detail', pk=pk)
        
        # Try to deliver the sale
        sale.deliver()
        messages.success(request, f"Goods delivered! Inventory has been updated for {sale.customer.name}.")
        
    except ValueError as exc:
        messages.error(request, f"Error delivering goods: {exc}")
    except Exception as exc:
        messages.error(request, f"Unexpected error delivering goods: {exc}")
        # Log the full error for debugging
        import traceback
        print(f"Error in deliver_sale_view: {exc}")
        print(traceback.format_exc())
    
    return redirect('sales:detail', pk=pk)


@require_POST
def mark_paid_view(request, pk):
    """Simple payment tracking - just update received amount."""
    sale = get_object_or_404(Sale, pk=pk)
    
    try:
        # Handle both total received amount and remaining payment
        total_received = request.POST.get('received_amount')
        remaining_payment = request.POST.get('remaining_payment')
        
        if remaining_payment and remaining_payment != '0':
            # Customer wants to pay just the remaining amount
            try:
                remaining_amount = Decimal(remaining_payment)
                if remaining_amount < 0:
                    messages.error(request, "Payment amount cannot be negative.")
                    return redirect('sales:detail', pk=pk)
                
                if remaining_amount > sale.remaining_amount:
                    messages.error(request, f"Cannot receive more than the remaining amount (${sale.remaining_amount}).")
                    return redirect('sales:detail', pk=pk)
                
                # Add the remaining payment to what's already received
                new_total_received = sale.received_amount + remaining_amount
                sale.received_amount = new_total_received
                sale.save()
                
                messages.success(request, f"Payment of ${remaining_amount} received! Total received: ${new_total_received}")
                
            except (ValueError, TypeError):
                messages.error(request, "Invalid remaining payment amount.")
                return redirect('sales:detail', pk=pk)
                
        elif total_received:
            # User wants to set the total received amount
            try:
                received_amount = Decimal(total_received)
                if received_amount < 0:
                    messages.error(request, "Received amount cannot be negative.")
                    return redirect('sales:detail', pk=pk)
                
                sale.received_amount = received_amount
                sale.save()
                
                if received_amount >= sale.total_amount:
                    messages.success(request, "Sale marked as fully paid!")
                else:
                    messages.success(request, f"Payment recorded. ${sale.remaining_amount} still owed.")
                    
            except (ValueError, TypeError):
                messages.error(request, "Invalid payment amount.")
                return redirect('sales:detail', pk=pk)
        else:
            messages.error(request, "Please enter a payment amount.")
            
    except Exception as exc:
        messages.error(request, f"Error updating payment: {exc}")
    
    return redirect('sales:detail', pk=pk)

