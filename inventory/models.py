from django.db import models

class Product(models.Model):
    PRODUCT_TYPES = (
        ('raw', 'Raw Material'),
        ('finished', 'Finished Product'),
    )

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    type = models.CharField(max_length=10, choices=PRODUCT_TYPES)
    current_stock = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.name


class StockTransaction(models.Model):
    MOVEMENT_TYPES = (
        ('in', 'Stock In'),
        ('out', 'Stock Out'),
    )

    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    movement_type = models.CharField(max_length=10, choices=MOVEMENT_TYPES)
    date = models.DateTimeField(auto_now_add=True)
    note = models.TextField(blank=True)

    def __str__(self):
        return f"{self.product.name} - {self.movement_type} - {self.quantity}"
