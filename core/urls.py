from django.contrib import admin
from django.urls import path, include
from django.conf import settings  # ✅ Needed for the DEBUG check

urlpatterns = [
    path('', include('home.urls')),
    path('admin/', admin.site.urls),
    path('inventory/', include('inventory.urls')),
    path('accounts/', include('accounts.urls')),
    path('sales/', include('sales.urls')),
    path('purchases/', include('purchases.urls')),
    path('vendors/', include('Vendors.urls')),
]

# ✅ Only include debug_toolbar in development
if settings.DEBUG:
    import debug_toolbar
    urlpatterns += [
        path('__debug__/', include(debug_toolbar.urls)),
    ]
