from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    LoginView,
    LogoutView,
    MeView,
    DashboardStatsView,
    SyncOffersView,
    CrawlBlogView,
    ReformatBlogView,
    BlogWriterDraftView,
    BlogWriterPublishView,
    RepairBlogCoversView,
    RepairGameCoversView,
    GameAdminViewSet,
    StoreAdminViewSet,
    PartnershipAdminViewSet,
    SponsorAdAdminViewSet,
    PartnerAdRequestAdminViewSet,
    ReviewAdminViewSet,
    ReviewVoteAdminViewSet,
    OfferAdminViewSet,
    UserAdminViewSet,
    SyncedGameAdminView,
    OutboundClickSummaryView,
    SitePageAdminViewSet,
    TrustedSiteAdminViewSet,
    TelegramChannelAdminViewSet,
    BlogPostAdminViewSet,
)
from .upload_views import (
    MediaUploadChunkView,
    MediaUploadCompleteView,
    MediaUploadInitView,
    MediaUploadView,
)
from .partner_admin_views import (
    PartnerCatalogImportAdminViewSet,
    StorePartnerAccessDisableView,
    StorePartnerAccessView,
)
from apps.common.analytics_views import (
    AnalyticsExcludeMyIpView,
    AnalyticsSummaryView,
)

router = DefaultRouter()
router.register('games', GameAdminViewSet, basename='admin-games')
router.register('stores', StoreAdminViewSet, basename='admin-stores')
router.register('partnerships', PartnershipAdminViewSet, basename='admin-partnerships')
router.register('sponsor-ads', SponsorAdAdminViewSet, basename='admin-sponsor-ads')
router.register(
    'partner-ad-requests',
    PartnerAdRequestAdminViewSet,
    basename='admin-partner-ad-requests',
)
router.register('reviews', ReviewAdminViewSet, basename='admin-reviews')
router.register('review-votes', ReviewVoteAdminViewSet, basename='admin-review-votes')
router.register('offers', OfferAdminViewSet, basename='admin-offers')
router.register('users', UserAdminViewSet, basename='admin-users')
router.register('pages', SitePageAdminViewSet, basename='admin-pages')
router.register('trusted-sites', TrustedSiteAdminViewSet, basename='admin-trusted-sites')
router.register(
    'telegram-channels',
    TelegramChannelAdminViewSet,
    basename='admin-telegram-channels',
)
router.register('blog-posts', BlogPostAdminViewSet, basename='admin-blog-posts')
router.register(
    'partner-imports',
    PartnerCatalogImportAdminViewSet,
    basename='admin-partner-imports',
)

urlpatterns = [
    path('auth/login/', LoginView.as_view(), name='admin-login'),
    path('auth/logout/', LogoutView.as_view(), name='admin-logout'),
    path('auth/me/', MeView.as_view(), name='admin-me'),
    path('stats/', DashboardStatsView.as_view(), name='admin-stats'),
    path('sync/offers/', SyncOffersView.as_view(), name='admin-sync-offers'),
    path('sync/blog/', CrawlBlogView.as_view(), name='admin-sync-blog'),
    path('sync/blog/reformat/', ReformatBlogView.as_view(), name='admin-reformat-blog'),
    path('sync/blog/repair-covers/', RepairBlogCoversView.as_view(), name='admin-repair-blog-covers'),
    path('blog-writer/draft/', BlogWriterDraftView.as_view(), name='admin-blog-writer-draft'),
    path(
        'blog-writer/publish/',
        BlogWriterPublishView.as_view(),
        name='admin-blog-writer-publish',
    ),
    path('sync/covers/repair/', RepairGameCoversView.as_view(), name='admin-repair-game-covers'),
    path('synced-games/', SyncedGameAdminView.as_view(), name='admin-synced-games'),
    path('clicks/summary/', OutboundClickSummaryView.as_view(), name='admin-clicks-summary'),
    path('analytics/summary/', AnalyticsSummaryView.as_view(), name='admin-analytics-summary'),
    path(
        'analytics/exclude-ip/',
        AnalyticsExcludeMyIpView.as_view(),
        name='admin-analytics-exclude-ip',
    ),
    path('media/upload/', MediaUploadView.as_view(), name='admin-media-upload'),
    path('media/upload/init/', MediaUploadInitView.as_view(), name='admin-media-upload-init'),
    path(
        'media/upload/chunk/',
        MediaUploadChunkView.as_view(),
        name='admin-media-upload-chunk',
    ),
    path(
        'media/upload/complete/',
        MediaUploadCompleteView.as_view(),
        name='admin-media-upload-complete',
    ),
    path(
        'stores/<slug:id>/partner-access/',
        StorePartnerAccessView.as_view(),
        name='admin-store-partner-access',
    ),
    path(
        'stores/<slug:id>/partner-access/disable/',
        StorePartnerAccessDisableView.as_view(),
        name='admin-store-partner-access-disable',
    ),
    path('', include(router.urls)),
    path('support/', include('apps.support.admin_urls')),
]
