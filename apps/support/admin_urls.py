from django.urls import path

from apps.support.views import (
    StaffAttachmentDownloadView,
    StaffCategoryListView,
    StaffTicketCloseView,
    StaffTicketDetailView,
    StaffTicketListCreateView,
    StaffTicketReplyView,
)

urlpatterns = [
    path('categories/', StaffCategoryListView.as_view(), name='admin-support-categories'),
    path('tickets/', StaffTicketListCreateView.as_view(), name='admin-support-tickets'),
    path('tickets/<int:ticket_id>/', StaffTicketDetailView.as_view(), name='admin-support-ticket'),
    path(
        'tickets/<int:ticket_id>/reply/',
        StaffTicketReplyView.as_view(),
        name='admin-support-reply',
    ),
    path(
        'tickets/<int:ticket_id>/close/',
        StaffTicketCloseView.as_view(),
        name='admin-support-close',
    ),
    path(
        'attachments/<int:attachment_id>/',
        StaffAttachmentDownloadView.as_view(),
        name='admin-support-attachment',
    ),
]
