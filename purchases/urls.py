# purchases/urls.py
from django.urls import path
from . import views

app_name = 'purchases'

urlpatterns = [
    path('', views.purchase_list, name='purchase_list'),
    path('new/', views.purchase_view, name='purchase_create'),
    path('suppliers/new/', views.supplier_create, name='supplier_create'),
    path('<int:pk>/', views.purchase_detail, name='detail'),
    path('<int:pk>/receive/', views.receive_purchase_view, name='receive'),
    path('<int:pk>/pay/', views.mark_paid_view, name='mark_paid'),
]
