from django.urls import path

from .views import (
    PartnerAdRequestListCreateView,
    PartnerBannerUploadView,
    PartnerClicksSummaryView,
    PartnerDashboardView,
    PartnerGamesView,
    PartnerImportListCreateView,
    PartnerLoginView,
    PartnerLogoutView,
    PartnerLogoUploadView,
    PartnerMediaUploadView,
    PartnerMeView,
    PartnerStoreProfileView,
)

urlpatterns = [
    path('auth/login/', PartnerLoginView.as_view(), name='partner-login'),
    path('auth/logout/', PartnerLogoutView.as_view(), name='partner-logout'),
    path('auth/me/', PartnerMeView.as_view(), name='partner-me'),
    path('dashboard/', PartnerDashboardView.as_view(), name='partner-dashboard'),
    path('store/', PartnerStoreProfileView.as_view(), name='partner-store'),
    path('media/logo/', PartnerLogoUploadView.as_view(), name='partner-logo'),
    path('media/upload/', PartnerMediaUploadView.as_view(), name='partner-media'),
    path(
        'media/banner/',
        PartnerBannerUploadView.as_view(),
        name='partner-banner',
    ),
    path('games/', PartnerGamesView.as_view(), name='partner-games'),
    path('imports/', PartnerImportListCreateView.as_view(), name='partner-imports'),
    path(
        'ad-requests/',
        PartnerAdRequestListCreateView.as_view(),
        name='partner-ad-requests',
    ),
    path(
        'clicks/summary/',
        PartnerClicksSummaryView.as_view(),
        name='partner-clicks-summary',
    ),
]
