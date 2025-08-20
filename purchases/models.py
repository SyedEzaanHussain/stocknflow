# purchases/models.py
from decimal import Decimal
from django.db import models, transaction
from django.utils import timezone
from inventory.models import Product, StockTransaction


class Supplier(models.Model):
    name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    balance_owed = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))

    def __str__(self):
        return self.name


class Purchase(models.Model):
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE)
    date = models.DateTimeField(default=timezone.now)
    invoice_number = models.CharField(max_length=100, blank=True)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    notes = models.TextField(blank=True)

    # NEW: mark whether goods were physically received (prevents double receive)
    received = models.BooleanField(default=False)

    def __str__(self):
        return f"Purchase from {self.supplier.name} - {self.date.strftime('%Y-%m-%d')}"

    @property
    def remaining_amount(self):
        return self.total_amount - self.paid_amount

    def get_items(self):
        """
        Return related purchase items. Keeps your code safe if related_name changes.
        """
        return self.items.all()

    def receive(self):
        """
        Apply this Purchase to inventory:
         - For each PurchaseItem: create a StockTransaction (+change),
           update Product.current_stock.
         - Mark purchase.received = True (prevents double apply).
        Raises ValueError if already received or no items.
        """
        if self.received:
            raise ValueError("This purchase has already been received.")

        items = list(self.get_items())
        if not items:
            raise ValueError("Purchase has no line items to receive.")

        with transaction.atomic():
            for pi in items:
                product: Product = pi.product

                qty = int(pi.quantity)  # Convert to int since current_stock is PositiveIntegerField
                unit_price = Decimal(pi.unit_price)

                # Update product stock
                product.current_stock += qty
                product.save()

                # create stock transaction (stock in)
                StockTransaction.objects.create(
                    product=product,
                    quantity=qty,
                    movement_type='in',
                    note=f"Received via Purchase {self.pk} from {self.supplier.name}"
                )

            # mark as received to avoid double application
            self.received = True
            self.save(update_fields=['received'])

        return True


class PurchaseItem(models.Model):
    purchase = models.ForeignKey(Purchase, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.product.name} x {self.quantity} @ {self.unit_price}"

    @property
    def total_price(self):
        return self.quantity * self.unit_price
