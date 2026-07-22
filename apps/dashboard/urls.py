from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    LoginView,
    MeView,
    DashboardStatsView,
    SyncOffersView,
    GameAdminViewSet,
    StoreAdminViewSet,
    ReviewAdminViewSet,
    OfferAdminViewSet,
)

router = DefaultRouter()
router.register('games', GameAdminViewSet, basename='admin-games')
router.register('stores', StoreAdminViewSet, basename='admin-stores')
router.register('reviews', ReviewAdminViewSet, basename='admin-reviews')
router.register('offers', OfferAdminViewSet, basename='admin-offers')

urlpatterns = [
    path('auth/login/', LoginView.as_view(), name='admin-login'),
    path('auth/me/', MeView.as_view(), name='admin-me'),
    path('stats/', DashboardStatsView.as_view(), name='admin-stats'),
    path('sync/offers/', SyncOffersView.as_view(), name='admin-sync-offers'),
    path('', include(router.urls)),
]
