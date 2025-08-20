from django.urls import path
from . import views

app_name = 'vendors'

urlpatterns = [
    # Vendor management
    path('', views.vendor_list, name='vendor_list'),
    path('vendors/new/', views.vendor_create, name='vendor_create'),
    path('vendors/<int:pk>/', views.vendor_detail, name='vendor_detail'),
    path('vendors/<int:pk>/edit/', views.vendor_edit, name='vendor_edit'),
    
    # Work orders
    path('work/', views.work_list, name='work_list'),
    path('work/new/', views.work_create, name='work_create'),
    path('work/<int:pk>/', views.work_detail, name='work_detail'),
    path('work/<int:pk>/give-materials/', views.give_materials_view, name='give_materials'),
    path('work/<int:pk>/receive-products/', views.receive_products_view, name='receive_products'),
    
    # Recipes
    path('recipes/', views.recipe_list, name='recipe_list'),
    path('recipes/<int:pk>/', views.recipe_detail, name='recipe_detail'),
]
