from django.urls import path

from .views import ReviewCreateView, ReviewVoteView

urlpatterns = [
    path('reviews/', ReviewCreateView.as_view(), name='review-create'),
    path('reviews/<int:pk>/vote/', ReviewVoteView.as_view(), name='review-vote'),
]
