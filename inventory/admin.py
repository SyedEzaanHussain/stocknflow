from django.contrib import admin

# Register your models here.

from .models import Product, StockTransaction
admin.site.register(Product)
admin.site.register(StockTransaction)