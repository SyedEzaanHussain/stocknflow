from django.urls import path
from . import views

app_name = 'inventory'

urlpatterns = [
    path('', views.inventory_changes, name='changes'),
    path('stock/', views.product_stock, name='stock'),
    path('products/new/', views.product_create, name='product_create'),
]
