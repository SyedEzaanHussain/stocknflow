from django.urls import path
from . import views

app_name = 'sales'

urlpatterns = [
    path('', views.sale_list, name='sale_list'),
    path('new/', views.sale_view, name='sale_create'),
    path('customers/new/', views.customer_create, name='customer_create'),
    path('<int:pk>/', views.sale_detail, name='detail'),
    path('<int:pk>/deliver/', views.deliver_sale_view, name='deliver'),
    path('<int:pk>/pay/', views.mark_paid_view, name='mark_paid'),
]
