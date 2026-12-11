from django.urls import path

from apps.support.views import (
    AttachmentDownloadView,
    CategoryListView,
    NoticeListView,
    TicketDetailView,
    TicketListCreateView,
    TicketReplyView,
    UnreadCountView,
)

urlpatterns = [
    path('categories/', CategoryListView.as_view(), name='support-categories'),
    path('tickets/', TicketListCreateView.as_view(), name='support-tickets'),
    path('tickets/<int:ticket_id>/', TicketDetailView.as_view(), name='support-ticket'),
    path('tickets/<int:ticket_id>/reply/', TicketReplyView.as_view(), name='support-ticket-reply'),
    path('notices/', NoticeListView.as_view(), name='support-notices'),
    path('unread-count/', UnreadCountView.as_view(), name='support-unread-count'),
    path(
        'attachments/<int:attachment_id>/',
        AttachmentDownloadView.as_view(),
        name='support-attachment',
    ),
]
