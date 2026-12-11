from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from apps.common.media_urls import media_urlpatterns
from apps.common.views import HealthView
from apps.marketplace.click_views import OutboundGoRedirectView

urlpatterns = [
    path('health/', HealthView.as_view(), name='health-root'),
    path('admin/', admin.site.urls),
    path('go/<uuid:token>/', OutboundGoRedirectView.as_view(), name='outbound-go-root'),
    path('api/v1/', include('apps.catalog.urls')),
    path('api/v1/', include('apps.marketplace.urls')),
    path('api/v1/', include('apps.reviews.urls')),
    path('api/v1/', include('apps.cart.urls')),
    path('api/v1/auth/', include('apps.accounts.urls')),
    path('api/v1/', include('apps.orders.urls')),
    path('api/v1/', include('apps.common.urls')),
    path('api/v1/manage/', include('apps.dashboard.urls')),
    path('api/v1/support/', include('apps.support.urls')),
    path('api/v1/partner/', include('apps.partner.urls')),
] + media_urlpatterns()
