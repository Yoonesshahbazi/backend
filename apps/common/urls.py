from django.urls import path

from apps.common.views import (
    BlogHomeTeaserView,
    BlogPostDetailView,
    BlogPostListView,
    SitePageDetailView,
)

urlpatterns = [
    path('pages/<slug:key>/', SitePageDetailView.as_view(), name='site-page'),
    path('blog/', BlogPostListView.as_view(), name='blog-list'),
    path('blog/home/', BlogHomeTeaserView.as_view(), name='blog-home'),
    path('blog/<slug:slug>/', BlogPostDetailView.as_view(), name='blog-detail'),
]
