from django.db import models, transaction
from django.utils import timezone
from decimal import Decimal
from inventory.models import Product, StockTransaction

# Create your models here.

class Vendor(models.Model):
    """Third party who does work for us (like making windows from our materials)"""
    name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    specialization = models.CharField(max_length=200, blank=True)  # Window making, welding, etc.
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
    
    def get_pending_work_count(self):
        return self.vendorwork_set.filter(status__in=['given', 'in_progress']).count()
    
    def get_completed_work_count(self):
        return self.vendorwork_set.filter(status='received').count()


class Recipe(models.Model):
    """Defines what raw materials are needed to make a finished product"""
    finished_product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='recipes')
    name = models.CharField(max_length=200)  # e.g., "Standard Aluminum Window"
    quantity_produced = models.DecimalField(max_digits=10, decimal_places=2, default=1)
    labor_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} -> {self.finished_product.name}"
    
    def total_material_cost(self):
        return sum(item.total_cost() for item in self.ingredients.all())
    
    def total_cost_per_unit(self):
        total_material = self.total_material_cost()
        if self.quantity_produced > 0:
            return (total_material + self.labor_cost) / self.quantity_produced
        return Decimal('0.00')


class RecipeIngredient(models.Model):
    recipe = models.ForeignKey(Recipe, related_name='ingredients', on_delete=models.CASCADE)
    raw_material = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity_needed = models.DecimalField(max_digits=10, decimal_places=2)
    
    def total_cost(self):
        # Use Product.price as the cost proxy
        return self.quantity_needed * self.raw_material.price
    
    def __str__(self):
        return f"{self.quantity_needed} {self.raw_material.name}"


class Production(models.Model):
    """When we make products from raw materials"""
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE)
    quantity_made = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateTimeField(default=timezone.now)
    total_cost = models.DecimalField(max_digits=12, decimal_places=2)
    notes = models.TextField(blank=True)
    
    def __str__(self):
        return f"Made {self.quantity_made} {self.recipe.finished_product.name}"


class VendorWork(models.Model):
    """When we give materials to vendor for processing"""
    STATUS_CHOICES = [
        ('given', 'Materials Given'),
        ('in_progress', 'Work In Progress'),
        ('completed', 'Work Completed'),
        ('received', 'Items Received'),
    ]
    
    vendor = models.ForeignKey(Vendor, on_delete=models.CASCADE)
    work_description = models.CharField(max_length=500)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='given')
    date_given = models.DateTimeField(default=timezone.now)
    expected_completion = models.DateTimeField(null=True, blank=True)
    date_received = models.DateTimeField(null=True, blank=True)
    work_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    notes = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.vendor.name} - {self.work_description[:50]}"
    
    @property
    def total_materials_given(self):
        """Total value of materials given to vendor"""
        return sum(item.total_value for item in self.items.filter(item_type='given'))
    
    @property
    def total_products_received(self):
        """Total value of products received from vendor"""
        return sum(item.total_value for item in self.items.filter(item_type='received'))
    
    def give_materials(self):
        """Give materials to vendor - update inventory"""
        try:
            with transaction.atomic():
                # Ensure there are materials to give
                given_items = list(self.items.filter(item_type='given'))
                if not given_items:
                    raise ValueError("No materials specified to give to vendor.")
                
                # Deduct materials from inventory
                for item in given_items:
                    product = item.product
                    if product.current_stock < int(item.quantity):
                        raise ValueError(f"Insufficient stock for {product.name}. Available: {product.current_stock}, Required: {int(item.quantity)}")
                    
                    # Update stock
                    product.current_stock -= int(item.quantity)
                    product.save()
                    
                    # Create stock transaction (quantity must be positive; movement_type denotes direction)
                    StockTransaction.objects.create(
                        product=product,
                        quantity=int(item.quantity),
                        movement_type='out',
                        note=f"Given to vendor {self.vendor.name} for {self.work_description}"
                    )
                
                # Move status forward
                self.status = 'in_progress'
                self.save()
                return True
                
        except Exception as exc:
            raise ValueError(f"Error giving materials to vendor: {exc}")
    
    def receive_products(self):
        """Receive finished products from vendor - update inventory"""
        try:
            with transaction.atomic():
                # Ensure there are products to receive
                received_items = list(self.items.filter(item_type='received'))
                if not received_items:
                    raise ValueError("No products specified to receive from vendor.")
                
                # Add products to inventory
                for item in received_items:
                    product = item.product
                    
                    # Update stock
                    product.current_stock += int(item.quantity)
                    product.save()
                    
                    # Create stock transaction
                    StockTransaction.objects.create(
                        product=product,
                        quantity=int(item.quantity),
                        movement_type='in',
                        note=f"Received from vendor {self.vendor.name} - {self.work_description}"
                    )
                
                # Finalize status
                self.status = 'received'
                self.date_received = timezone.now()
                self.save()
                return True
                
        except Exception as exc:
            raise ValueError(f"Error receiving products from vendor: {exc}")


class VendorWorkItem(models.Model):
    """Materials given to vendor or products received back"""
    ITEM_TYPES = [
        ('given', 'Material Given'),
        ('received', 'Product Received'),
    ]
    
    vendor_work = models.ForeignKey(VendorWork, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    item_type = models.CharField(max_length=10, choices=ITEM_TYPES)
    
    def __str__(self):
        return f"{self.quantity} {self.product.name} ({self.get_item_type_display()})"
    
    @property
    def total_value(self):
        """Calculate total value; use Product.price as proxy for both cost and selling price"""
        return self.quantity * self.product.price
