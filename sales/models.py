from django.db import models, transaction
from decimal import Decimal
from django.utils import timezone
from inventory.models import Product, StockTransaction


class Customer(models.Model):
    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    balance_due = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    
    def __str__(self):
        return self.name


class Sale(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    date = models.DateTimeField(default=timezone.now)
    invoice_number = models.CharField(max_length=100, blank=True)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    received_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    notes = models.TextField(blank=True)
    
    # NEW: mark whether goods were delivered (prevents double delivery)
    delivered = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Sale to {self.customer.name} - {self.date.strftime('%Y-%m-%d')}"
    
    @property
    def remaining_amount(self):
        return self.total_amount - self.received_amount

    def get_items(self):
        """
        Return related sale items. Keeps your code safe if related_name changes.
        """
        return self.items.all()

    def deliver(self):
        """
        Apply this Sale to inventory:
         - For each SaleItem: create a StockTransaction (-change),
           update Product.current_stock.
         - Mark sale.delivered = True (prevents double apply).
        Raises ValueError if already delivered or no items.
        """
        if self.delivered:
            raise ValueError("This sale has already been delivered.")

        items = list(self.get_items())
        if not items:
            raise ValueError("Sale has no line items to deliver.")

        with transaction.atomic():
            for si in items:
                product: Product = si.product

                qty = int(si.quantity)  # Convert to int since current_stock is PositiveIntegerField

                # Check if we have enough stock
                if product.current_stock < qty:
                    raise ValueError(f"Insufficient stock for {product.name}. Available: {product.current_stock}, Required: {qty}")

                # Update product stock
                product.current_stock -= qty
                product.save()

                # create stock transaction (stock out)
                StockTransaction.objects.create(
                    product=product,
                    quantity=qty,
                    movement_type='out',
                    note=f"Delivered via Sale {self.pk} to {self.customer.name}"
                )

            # mark as delivered to avoid double application
            self.delivered = True
            self.save(update_fields=['delivered'])

        return True


class SaleItem(models.Model):
    sale = models.ForeignKey(Sale, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    cost_price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))  # For profit calculation
    
    def __str__(self):
        return f"{self.product.name} x {self.quantity} @ {self.unit_price}"
    
    @property
    def total_price(self):
        return self.quantity * self.unit_price
    
    @property
    def profit(self):
        return (self.unit_price - self.cost_price) * self.quantity