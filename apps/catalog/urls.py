from django.urls import path
from .views import (
    GameListView,
    TrendingGamesView,
    FeaturedGamesView,
    GameSearchView,
    GameDetailView,
    BannerListView,
)

urlpatterns = [
    path('banners/', BannerListView.as_view(), name='banners'),
    path('games/', GameListView.as_view(), name='game-list'),
    path('games/trending/', TrendingGamesView.as_view(), name='game-trending'),
    path('games/featured/', FeaturedGamesView.as_view(), name='game-featured'),
    path('games/search/', GameSearchView.as_view(), name='game-search'),
    path('games/<slug:id>/', GameDetailView.as_view(), name='game-detail'),
]
