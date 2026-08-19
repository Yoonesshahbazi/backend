from django.urls import path

from apps.common.views import (
    BlogHomeTeaserView,
    BlogPostDetailView,
    BlogPostListView,
    HealthView,
    HotGameCalendarView,
    SitePageDetailView,
)
from apps.common.analytics_views import AnalyticsCollectView

urlpatterns = [
    path('pages/<slug:key>/', SitePageDetailView.as_view(), name='site-page'),
    path('blog/', BlogPostListView.as_view(), name='blog-list'),
    path('blog/home/', BlogHomeTeaserView.as_view(), name='blog-home'),
    path('blog/calendar/', HotGameCalendarView.as_view(), name='blog-calendar'),
    path('blog/<slug:slug>/', BlogPostDetailView.as_view(), name='blog-detail'),
    path('analytics/collect/', AnalyticsCollectView.as_view(), name='analytics-collect'),
    path('health/', HealthView.as_view(), name='health'),
]
