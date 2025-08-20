from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from django.db.models import Q, F
from decimal import Decimal

from .models import Vendor, VendorWork, VendorWorkItem, Recipe, RecipeIngredient
from inventory.models import Product


def vendor_list(request):
    """Show all vendors with pagination and search."""
    search_query = request.GET.get('search', '')
    specialization_filter = request.GET.get('specialization', '')
    status_filter = request.GET.get('status', '')
    
    vendors = Vendor.objects.all().order_by('name')
    
    if search_query:
        vendors = vendors.filter(
            Q(name__icontains=search_query) |
            Q(contact_person__icontains=search_query) |
            Q(phone__icontains=search_query) |
            Q(email__icontains=search_query)
        )
    
    if specialization_filter:
        vendors = vendors.filter(specialization__icontains=specialization_filter)
    
    if status_filter == 'active':
        vendors = vendors.filter(is_active=True)
    elif status_filter == 'inactive':
        vendors = vendors.filter(is_active=False)
    
    # Pagination
    paginator = Paginator(vendors, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'vendors': page_obj,
        'search_query': search_query,
        'specialization_filter': specialization_filter,
        'status_filter': status_filter,
        'total_vendors': vendors.count(),
    }
    
    return render(request, 'vendors/vendor_list.html', context)


def vendor_detail(request, pk):
    """Show vendor details and their work history."""
    vendor = get_object_or_404(Vendor, pk=pk)
    work_orders = vendor.vendorwork_set.all().order_by('-date_given')
    
    # Get recent work
    recent_work = work_orders[:5]
    
    # Get statistics
    total_work = work_orders.count()
    pending_work = work_orders.filter(status__in=['given', 'in_progress']).count()
    completed_work = work_orders.filter(status='received').count()
    
    context = {
        'vendor': vendor,
        'recent_work': recent_work,
        'total_work': total_work,
        'pending_work': pending_work,
        'completed_work': completed_work,
    }
    
    return render(request, 'vendors/vendor_detail.html', context)


def vendor_create(request):
    """Create a new vendor."""
    if request.method == 'POST':
        try:
            vendor = Vendor.objects.create(
                name=request.POST['name'].strip(),
                contact_person=request.POST.get('contact_person', '').strip(),
                phone=request.POST.get('phone', '').strip(),
                email=request.POST.get('email', '').strip(),
                address=request.POST.get('address', '').strip(),
                specialization=request.POST.get('specialization', '').strip(),
                is_active=request.POST.get('is_active') == 'on'
            )
            messages.success(request, f"Vendor '{vendor.name}' created successfully!")
            return redirect('vendors:vendor_detail', pk=vendor.pk)
            
        except Exception as exc:
            messages.error(request, f"Error creating vendor: {exc}")
    
    return render(request, 'vendors/vendor_form.html')


def vendor_edit(request, pk):
    """Edit an existing vendor."""
    vendor = get_object_or_404(Vendor, pk=pk)
    
    if request.method == 'POST':
        try:
            vendor.name = request.POST['name'].strip()
            vendor.contact_person = request.POST.get('contact_person', '').strip()
            vendor.phone = request.POST.get('phone', '').strip()
            vendor.email = request.POST.get('email', '').strip()
            vendor.address = request.POST.get('address', '').strip()
            vendor.specialization = request.POST.get('specialization', '').strip()
            vendor.is_active = request.POST.get('is_active') == 'on'
            vendor.save()
            
            messages.success(request, f"Vendor '{vendor.name}' updated successfully!")
            return redirect('vendors:vendor_detail', pk=vendor.pk)
            
        except Exception as exc:
            messages.error(request, f"Error updating vendor: {exc}")
    
    return render(request, 'vendors/vendor_form.html', {'vendor': vendor})


def work_list(request):
    """Show all vendor work orders with pagination and search."""
    search_query = request.GET.get('search', '')
    vendor_filter = request.GET.get('vendor', '')
    status_filter = request.GET.get('status', '')
    
    work_orders = VendorWork.objects.all().order_by('-date_given')
    
    if search_query:
        work_orders = work_orders.filter(
            Q(vendor__name__icontains=search_query) |
            Q(work_description__icontains=search_query) |
            Q(notes__icontains=search_query)
        )
    
    if vendor_filter:
        work_orders = work_orders.filter(vendor_id=vendor_filter)
    
    if status_filter:
        work_orders = work_orders.filter(status=status_filter)
    
    # Pagination
    paginator = Paginator(work_orders, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get vendors for filter dropdown
    vendors = Vendor.objects.filter(is_active=True).order_by('name')
    
    context = {
        'work_orders': page_obj,
        'vendors': vendors,
        'search_query': search_query,
        'vendor_filter': vendor_filter,
        'status_filter': status_filter,
        'total_work': work_orders.count(),
    }
    
    return render(request, 'vendors/work_list.html', context)


def work_create(request):
    """Create a new vendor work order."""
    if request.method == 'POST':
        try:
            vendor = Vendor.objects.get(id=request.POST['vendor_id'])
            
            work_order = VendorWork.objects.create(
                vendor=vendor,
                work_description=request.POST['work_description'].strip(),
                expected_completion=request.POST.get('expected_completion') or None,
                work_cost=Decimal(request.POST.get('work_cost', '0') or '0'),
                notes=request.POST.get('notes', '').strip()
            )
            
            # Add materials given to vendor
            item_count = int(request.POST.get('item_count', 0))
            for i in range(item_count):
                try:
                    product = Product.objects.get(id=request.POST[f'product_{i}'])
                    quantity = Decimal(request.POST[f'qty_{i}'])
                    
                    if quantity > 0:
                        VendorWorkItem.objects.create(
                            vendor_work=work_order,
                            product=product,
                            quantity=quantity,
                            item_type='given'
                        )
                except (Product.DoesNotExist, ValueError, TypeError):
                    continue
            
            # Add expected products to receive
            received_count = int(request.POST.get('received_count', 0))
            for i in range(received_count):
                try:
                    product = Product.objects.get(id=request.POST[f'received_product_{i}'])
                    quantity = Decimal(request.POST[f'received_qty_{i}'])
                    
                    if quantity > 0:
                        VendorWorkItem.objects.create(
                            vendor_work=work_order,
                            product=product,
                            quantity=quantity,
                            item_type='received'
                        )
                except (Product.DoesNotExist, ValueError, TypeError):
                    continue
            
            messages.success(request, f"Work order #{work_order.pk} created successfully!")
            return redirect('vendors:work_detail', pk=work_order.pk)
            
        except Vendor.DoesNotExist:
            messages.error(request, "Please select a valid vendor.")
        except Exception as exc:
            messages.error(request, f"Error creating work order: {exc}")
    
    vendors = Vendor.objects.filter(is_active=True).order_by('name')
    products = Product.objects.all().order_by('name')
    
    if not vendors.exists():
        messages.warning(request, "No active vendors found. Please add vendors first.")
    
    if not products.exists():
        messages.warning(request, "No products found. Please add products first.")
    
    return render(request, 'vendors/work_form.html', {
        'vendors': vendors,
        'products': products
    })


def work_detail(request, pk):
    """Show work order details."""
    work_order = get_object_or_404(VendorWork, pk=pk)
    materials_given = work_order.items.filter(item_type='given')
    products_received = work_order.items.filter(item_type='received')
    
    context = {
        'work_order': work_order,
        'materials_given': materials_given,
        'products_received': products_received,
    }
    
    return render(request, 'vendors/work_detail.html', context)


@require_POST
def give_materials_view(request, pk):
    """Give materials to vendor - update inventory."""
    work_order = get_object_or_404(VendorWork, pk=pk)
    
    if work_order.status != 'given':
        messages.warning(request, "Materials can only be given for new work orders.")
        return redirect('vendors:work_detail', pk=pk)
    
    try:
        work_order.give_materials()
        messages.success(request, f"Materials given to {work_order.vendor.name}! Inventory updated.")
        
    except ValueError as exc:
        messages.error(request, f"Error giving materials: {exc}")
    except Exception as exc:
        messages.error(request, f"Unexpected error: {exc}")
    
    return redirect('vendors:work_detail', pk=pk)


@require_POST
def receive_products_view(request, pk):
    """Receive finished products from vendor - update inventory."""
    work_order = get_object_or_404(VendorWork, pk=pk)
    
    if work_order.status == 'received':
        messages.warning(request, "Products have already been received.")
        return redirect('vendors:work_detail', pk=pk)
    
    try:
        work_order.receive_products()
        messages.success(request, f"Products received from {work_order.vendor.name}! Inventory updated.")
        
    except ValueError as exc:
        messages.error(request, f"Error receiving products: {exc}")
    except Exception as exc:
        messages.error(request, f"Unexpected error: {exc}")
    
    return redirect('vendors:work_detail', pk=pk)


def recipe_list(request):
    """Show all recipes."""
    recipes = Recipe.objects.filter(is_active=True).order_by('name')
    
    context = {
        'recipes': recipes,
    }
    
    return render(request, 'vendors/recipe_list.html', context)


def recipe_detail(request, pk):
    """Show recipe details."""
    recipe = get_object_or_404(Recipe, pk=pk)
    ingredients = recipe.ingredients.all()
    
    context = {
        'recipe': recipe,
        'ingredients': ingredients,
    }
    
    return render(request, 'vendors/recipe_detail.html', context)
