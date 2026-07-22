from django.urls import path
from .views import StoreListView, CapacityListView, SyncMetaView

urlpatterns = [
    path('stores/', StoreListView.as_view(), name='stores'),
    path('capacities/', CapacityListView.as_view(), name='capacities'),
    path('meta/sync/', SyncMetaView.as_view(), name='sync-meta'),
]
