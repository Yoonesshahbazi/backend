"""Staff media upload — delegates to apps.common.media_service (S3/Volume + optimize)."""
from __future__ import annotations

from django.conf import settings
from rest_framework import parsers, status, views
from rest_framework.response import Response

from apps.common.media_service import AUDIO_MAX_BYTES, save_upload
from apps.common.permissions import IsStaffUser
from apps.dashboard.chunked_upload import (
    complete_voice_upload,
    init_voice_upload,
    save_voice_chunk,
)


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


class MediaUploadInitView(views.APIView):
    """Start a chunked voice upload that can pass the Vercel body cap."""

    permission_classes = [IsStaffUser]

    def post(self, request):
        folder = (request.data.get('folder') or '').strip().lower()
        if folder != 'voice':
            return Response(
                {'detail': 'آپلود تکه‌تکه فقط برای وویس است.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            result = init_voice_upload(
                user_id=request.user.id,
                name=request.data.get('name') or '',
                size=request.data.get('size') or 0,
                content_type=request.data.get('contentType')
                or request.data.get('content_type')
                or '',
            )
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(result, status=status.HTTP_201_CREATED)


class MediaUploadChunkView(views.APIView):
    permission_classes = [IsStaffUser]
    parser_classes = [parsers.MultiPartParser, parsers.FormParser]

    def post(self, request):
        upload = request.FILES.get('file')
        if not upload:
            return Response(
                {'detail': 'تکه فایل الزامی است.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            result = save_voice_chunk(
                user_id=request.user.id,
                upload_id=request.data.get('uploadId') or request.data.get('upload_id') or '',
                index=request.data.get('index') or 0,
                data=upload.read(),
            )
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except FileNotFoundError:
            return Response(
                {'detail': 'آپلود پیدا نشد. از اول شروع کن.'},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(result)


class MediaUploadCompleteView(views.APIView):
    permission_classes = [IsStaffUser]

    def post(self, request):
        try:
            result = complete_voice_upload(
                user_id=request.user.id,
                upload_id=request.data.get('uploadId') or request.data.get('upload_id') or '',
            )
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except FileNotFoundError:
            return Response(
                {'detail': 'آپلود پیدا نشد. از اول شروع کن.'},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(result, status=status.HTTP_201_CREATED)
