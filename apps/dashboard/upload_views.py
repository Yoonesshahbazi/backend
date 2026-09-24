"""Staff media upload — delegates to apps.common.media_service (S3/Volume + optimize)."""
from __future__ import annotations

from django.conf import settings
from rest_framework import parsers, status, views
from rest_framework.response import Response

from apps.common.media_service import AUDIO_MAX_BYTES, save_upload
from apps.common.permissions import IsStaffUser


class MediaUploadView(views.APIView):
    """POST multipart/form-data: file + optional folder (covers|banners|stores|sponsors|blog|voice)."""

    permission_classes = [IsStaffUser]
    parser_classes = [parsers.MultiPartParser, parsers.FormParser]

    def post(self, request):
        upload = request.FILES.get('file') or request.FILES.get('image')
        if not upload:
            return Response(
                {'detail': 'فایل الزامی است (file).'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        folder = (request.data.get('folder') or 'covers').strip()
        extra = {}
        if folder.lower() == 'voice':
            extra['max_bytes'] = getattr(
                settings, 'MEDIA_VOICE_UPLOAD_MAX_BYTES', AUDIO_MAX_BYTES
            )
        try:
            result = save_upload(upload, folder=folder, request=request, **extra)
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(result, status=status.HTTP_201_CREATED)
