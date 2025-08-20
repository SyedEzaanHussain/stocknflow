# purchases/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from decimal import Decimal
from django.views.decorators.http import require_POST
from django.urls import reverse
from django.core.paginator import Paginator
from django.db.models import Q, F

from .models import Supplier, Purchase, PurchaseItem
from inventory.models import Product


def supplier_create(request):
    next_url = request.GET.get('next') or request.POST.get('next') or ''
    if request.method == 'POST':
        name = (request.POST.get('name') or '').strip()
        contact_person = (request.POST.get('contact_person') or '').strip()
        phone = (request.POST.get('phone') or '').strip()
        address = (request.POST.get('address') or '').strip()
        if not name:
            messages.error(request, 'Name is required.')
            return render(request, 'purchases/supplier_form.html', {
                'next': next_url,
                'form': {
                    'name': name,
                    'contact_person': contact_person,
                    'phone': phone,
                    'address': address,
                }
            })
        supplier = Supplier.objects.create(
            name=name,
            contact_person=contact_person,
            phone=phone,
            address=address,
        )
        messages.success(request, f"Supplier '{supplier.name}' created.")
        return render(request, 'purchases/supplier_success.html', {
            'next': next_url,
            'supplier': supplier,
        })
    return render(request, 'purchases/supplier_form.html', {'next': next_url})


def purchase_view(request):
    """
    Simple purchase creation for non-accountants.
    Just record what you bought, from whom, and update inventory.
    """
    if request.method == 'POST':
        try:
            supplier = Supplier.objects.get(id=request.POST['supplier_id'])
        except Supplier.DoesNotExist:
            messages.error(request, "Please select a valid supplier.")
            return redirect('purchases:purchase_list')

        # Get basic purchase info
        invoice_number = request.POST.get('invoice', '').strip()
        notes = request.POST.get('notes', '').strip()
        paid_amount = Decimal(request.POST.get('paid', '0') or '0')
        
        # Get items
        items_data = []
        item_count = int(request.POST.get('item_count', 0))
        
        if item_count == 0:
            messages.error(request, "Please add at least one item to the purchase.")
            return redirect('purchases:purchase_list')

        total_amount = Decimal('0.00')
        
        for i in range(item_count):
            try:
                product = Product.objects.get(id=request.POST[f'product_{i}'])
                quantity = Decimal(request.POST[f'qty_{i}'])
                unit_price = Decimal(request.POST[f'price_{i}'])
                
                if quantity <= 0:
                    messages.error(request, f"Quantity for {product.name} must be greater than 0.")
                    return redirect('purchases:purchase_list')
                
                if unit_price < 0:
                    messages.error(request, f"Price for {product.name} cannot be negative.")
                    return redirect('purchases:purchase_list')
                
                item_total = quantity * unit_price
                total_amount += item_total
                
                items_data.append({
                    'product': product,
                    'quantity': quantity,
                    'unit_price': unit_price
                })
                
            except (Product.DoesNotExist, ValueError, TypeError) as exc:
                messages.error(request, f"Invalid data for item {i+1}. Please check all fields.")
                return redirect('purchases:purchase_list')

        # Create purchase
        try:
            purchase = Purchase.objects.create(
                supplier=supplier,
                total_amount=total_amount,
                paid_amount=paid_amount,
                invoice_number=invoice_number,
                notes=notes
            )
            
            # Create purchase items
            for item_data in items_data:
                PurchaseItem.objects.create(
                    purchase=purchase,
                    product=item_data['product'],
                    quantity=item_data['quantity'],
                    unit_price=item_data['unit_price']
                )
            
            # Auto-receive goods if checkbox is checked
            receive_now = request.POST.get('receive_now') == 'on'
            if receive_now:
                try:
                    purchase.receive()
                    messages.success(request, f"Purchase #{purchase.pk} created and goods received! Inventory updated.")
                except Exception as exc:
                    messages.warning(request, f"Purchase #{purchase.pk} created but could not receive goods: {exc}")
            else:
                messages.success(request, f"Purchase #{purchase.pk} created successfully! Don't forget to receive the goods when they arrive.")
            
            return redirect('purchases:detail', pk=purchase.pk)
            
        except Exception as exc:
            messages.error(request, f"Could not create purchase: {exc}")
            return redirect('purchases:purchase_list')

    suppliers = Supplier.objects.all().order_by('name')
    products = Product.objects.all().order_by('name')
    
    if not suppliers.exists():
        messages.warning(request, "No suppliers found. Please add suppliers first.")
    
    if not products.exists():
        messages.warning(request, "No products found. Please add products first.")
    
    return render(request, 'purchases/index.html', {
        'suppliers': suppliers,
        'products': products
    })


def purchase_list(request):
    """Show all purchases with pagination and search."""
    # Get search parameters
    search_query = request.GET.get('search', '')
    supplier_filter = request.GET.get('supplier', '')
    status_filter = request.GET.get('status', '')
    
    # Start with all purchases
    purchases = Purchase.objects.all().order_by('-date')
    
    # Apply search filters
    if search_query:
        purchases = purchases.filter(
            Q(supplier__name__icontains=search_query) |
            Q(invoice_number__icontains=search_query) |
            Q(notes__icontains=search_query)
        )
    
    if supplier_filter:
        purchases = purchases.filter(supplier_id=supplier_filter)
    
    if status_filter:
        if status_filter == 'received':
            purchases = purchases.filter(received=True)
        elif status_filter == 'pending':
            purchases = purchases.filter(received=False)
        elif status_filter == 'paid':
            purchases = purchases.filter(paid_amount__gte=F('total_amount'))
        elif status_filter == 'unpaid':
            purchases = purchases.filter(paid_amount__lt=F('total_amount'))
    
    # Pagination
    paginator = Paginator(purchases, 12)  # Show 12 purchases per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get suppliers for filter dropdown
    suppliers = Supplier.objects.all().order_by('name')
    
    context = {
        'purchases': page_obj,
        'suppliers': suppliers,
        'search_query': search_query,
        'supplier_filter': supplier_filter,
        'status_filter': status_filter,
        'total_purchases': purchases.count(),
    }
    
    return render(request, 'purchases/list.html', context)


def purchase_detail(request, pk):
    """Show purchase details with simple status."""
    purchase = get_object_or_404(Purchase, pk=pk)
    items = purchase.items.all()
    
    # Calculate simple status
    status = "Received" if purchase.received else "Pending"
    payment_status = "Paid" if purchase.paid_amount >= purchase.total_amount else "Partially Paid" if purchase.paid_amount > 0 else "Unpaid"
    
    return render(request, 'purchases/detail.html', {
        'purchase': purchase, 
        'items': items,
        'status': status,
        'payment_status': payment_status
    })


@require_POST
def receive_purchase_view(request, pk):
    """Simple goods receipt - just update inventory."""
    purchase = get_object_or_404(Purchase, pk=pk)
    
    if purchase.received:
        messages.warning(request, "These goods have already been received.")
        return redirect('purchases:detail', pk=pk)
    
    try:
        # Check if purchase has items
        items = purchase.items.all()
        if not items.exists():
            messages.error(request, "Cannot receive purchase with no items.")
            return redirect('purchases:detail', pk=pk)
        
        # Try to receive the purchase
        purchase.receive()
        messages.success(request, f"Goods received! Inventory has been updated for {purchase.supplier.name}.")
        
    except ValueError as exc:
        messages.error(request, f"Error receiving goods: {exc}")
    except Exception as exc:
        messages.error(request, f"Unexpected error receiving goods: {exc}")
        # Log the full error for debugging
        import traceback
        print(f"Error in receive_purchase_view: {exc}")
        print(traceback.format_exc())
    
    return redirect('purchases:detail', pk=pk)


@require_POST
def mark_paid_view(request, pk):
    """Simple payment tracking - just update paid amount."""
    purchase = get_object_or_404(Purchase, pk=pk)
    
    try:
        # Handle both total paid amount and remaining payment
        total_paid = request.POST.get('paid_amount')
        remaining_payment = request.POST.get('remaining_payment')
        
        if remaining_payment and remaining_payment != '0':
            # User wants to pay just the remaining amount
            try:
                remaining_amount = Decimal(remaining_payment)
                if remaining_amount < 0:
                    messages.error(request, "Payment amount cannot be negative.")
                    return redirect('purchases:detail', pk=pk)
                
                if remaining_amount > purchase.remaining_amount:
                    messages.error(request, f"Cannot pay more than the remaining amount (${purchase.remaining_amount}).")
                    return redirect('purchases:detail', pk=pk)
                
                # Add the remaining payment to what's already paid
                new_total_paid = purchase.paid_amount + remaining_amount
                purchase.paid_amount = new_total_paid
                purchase.save()
                
                messages.success(request, f"Payment of ${remaining_amount} recorded! Total paid: ${new_total_paid}")
                
            except (ValueError, TypeError):
                messages.error(request, "Invalid remaining payment amount.")
                return redirect('purchases:detail', pk=pk)
                
        elif total_paid:
            # User wants to set the total paid amount
            try:
                paid_amount = Decimal(total_paid)
                if paid_amount < 0:
                    messages.error(request, "Paid amount cannot be negative.")
                    return redirect('purchases:detail', pk=pk)
                
                purchase.paid_amount = paid_amount
                purchase.save()
                
                if paid_amount >= purchase.total_amount:
                    messages.success(request, "Purchase marked as fully paid!")
                else:
                    messages.success(request, f"Payment recorded. ${purchase.remaining_amount} still owed.")
                    
            except (ValueError, TypeError):
                messages.error(request, "Invalid payment amount.")
                return redirect('purchases:detail', pk=pk)
        else:
            messages.error(request, "Please enter a payment amount.")
            
    except Exception as exc:
        messages.error(request, f"Error updating payment: {exc}")
    
    return redirect('purchases:detail', pk=pk)