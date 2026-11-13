from django.urls import path
from .click_views import (
    OutboundClickCreateView,
    OutboundConversionView,
    OutboundGoRedirectView,
)
from .partnership_views import PartnershipCreateView
from .views import (
    CapacityListView,
    StoreDetailView,
    StoreDiscountCodeView,
    StoreLikeToggleView,
    StoreListView,
    SyncMetaView,
)

urlpatterns = [
    path('stores/', StoreListView.as_view(), name='stores'),
    path('stores/<slug:id>/like/', StoreLikeToggleView.as_view(), name='store-like'),
    path(
        'stores/<slug:id>/discount-code/',
        StoreDiscountCodeView.as_view(),
        name='store-discount-code',
    ),
    path('stores/<slug:id>/', StoreDetailView.as_view(), name='store-detail'),
    path('capacities/', CapacityListView.as_view(), name='capacities'),
    path('meta/sync/', SyncMetaView.as_view(), name='sync-meta'),
    path('partnerships/', PartnershipCreateView.as_view(), name='partnership-create'),
    path('clicks/outbound/', OutboundClickCreateView.as_view(), name='outbound-click'),
    path('clicks/conversion/', OutboundConversionView.as_view(), name='outbound-conversion'),
    path('go/<uuid:token>/', OutboundGoRedirectView.as_view(), name='outbound-go'),
]
