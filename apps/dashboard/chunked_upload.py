"""Assemble a large voice upload from small chunks (Vercel proxy body cap)."""
from __future__ import annotations

import json
import math
import tempfile
import uuid
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage

from apps.common.media_service import AUDIO_MAX_BYTES

VOICE_CHUNK_BYTES = 3 * 1024 * 1024


def voice_upload_limit() -> int:
    return int(getattr(settings, 'MEDIA_VOICE_UPLOAD_MAX_BYTES', AUDIO_MAX_BYTES))


def _meta_key(upload_id: str) -> str:
    return f'_uploads/{upload_id}/meta.json'


def _chunk_key(upload_id: str, index: int) -> str:
    return f'_uploads/{upload_id}/{index:05d}'


def _safe_id(raw: str) -> str:
    value = (raw or '').strip()
    if len(value) < 8 or any(ch not in '0123456789abcdef-' for ch in value.lower()):
        raise ValueError('شناسه آپلود نامعتبر است.')
    return value


def _read_json(key: str) -> dict:
    if not default_storage.exists(key):
        raise FileNotFoundError(key)
    with default_storage.open(key, 'rb') as fh:
        return json.loads(fh.read().decode('utf-8'))


def _write_json(key: str, payload: dict) -> None:
    if default_storage.exists(key):
        default_storage.delete(key)
    default_storage.save(
        key, ContentFile(json.dumps(payload).encode('utf-8'), name=Path(key).name)
    )


def init_voice_upload(*, user_id: int, name: str, size: int, content_type: str = '') -> dict:
    limit = voice_upload_limit()
    size = int(size or 0)
    if size <= 0:
        raise ValueError('حجم فایل نامعتبر است.')
    if size > limit:
        mb = max(1, round(limit / (1024 * 1024)))
        raise ValueError(f'حجم فایل صوتی حداکثر {mb} مگابایت است.')
    name = Path(name or 'voice.bin').name
    if not name:
        raise ValueError('نام فایل الزامی است.')
    upload_id = str(uuid.uuid4())
    chunk_count = max(1, math.ceil(size / VOICE_CHUNK_BYTES))
    _write_json(
        _meta_key(upload_id),
        {
            'user_id': int(user_id),
            'folder': 'voice',
            'name': name,
            'size': size,
            'content_type': (content_type or '')[:80],
            'chunk_count': chunk_count,
            'received': [],
        },
    )
    return {
        'upload_id': upload_id,
        'chunk_size': VOICE_CHUNK_BYTES,
        'chunk_count': chunk_count,
    }


def save_voice_chunk(*, user_id: int, upload_id: str, index: int, data: bytes) -> dict:
    upload_id = _safe_id(upload_id)
    index = int(index)
    meta = _read_json(_meta_key(upload_id))
    if int(meta.get('user_id') or 0) != int(user_id):
        raise ValueError('این آپلود مال شما نیست.')
    if index < 0 or index >= int(meta['chunk_count']):
        raise ValueError('شماره تکه نامعتبر است.')
    if not data:
        raise ValueError('تکه خالی است.')
    if len(data) > VOICE_CHUNK_BYTES + 1024:
        raise ValueError('تکه بزرگ‌تر از حد مجاز است.')
    key = _chunk_key(upload_id, index)
    if default_storage.exists(key):
        default_storage.delete(key)
    default_storage.save(key, ContentFile(data, name=Path(key).name))
    received = set(meta.get('received') or [])
    received.add(index)
    meta['received'] = sorted(received)
    _write_json(_meta_key(upload_id), meta)
    return {'ok': True, 'received': len(meta['received']), 'chunk_count': meta['chunk_count']}


def _cleanup(upload_id: str, chunk_count: int) -> None:
    for index in range(int(chunk_count or 0)):
        key = _chunk_key(upload_id, index)
        if default_storage.exists(key):
            default_storage.delete(key)
    meta_key = _meta_key(upload_id)
    if default_storage.exists(meta_key):
        default_storage.delete(meta_key)


class AssembledUpload:
    def __init__(self, path: str, name: str, content_type: str, size: int):
        self.file = open(path, 'rb')
        self.name = name
        self.content_type = content_type
        self.size = size

    def read(self, *args, **kwargs):
        return self.file.read(*args, **kwargs)

    def seek(self, *args, **kwargs):
        return self.file.seek(*args, **kwargs)

    def close(self):
        self.file.close()


def complete_voice_upload(*, user_id: int, upload_id: str):
    from apps.common.media_service import save_upload

    upload_id = _safe_id(upload_id)
    meta = _read_json(_meta_key(upload_id))
    if int(meta.get('user_id') or 0) != int(user_id):
        raise ValueError('این آپلود مال شما نیست.')
    chunk_count = int(meta['chunk_count'])
    received = set(meta.get('received') or [])
    missing = [i for i in range(chunk_count) if i not in received]
    if missing:
        raise ValueError('همه تکه‌ها نرسیده‌اند.')
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=Path(meta['name']).suffix or '.bin')
    try:
        written = 0
        for index in range(chunk_count):
            with default_storage.open(_chunk_key(upload_id, index), 'rb') as fh:
                while True:
                    block = fh.read(1024 * 256)
                    if not block:
                        break
                    tmp.write(block)
                    written += len(block)
        tmp.flush()
        tmp.close()
        if written > voice_upload_limit():
            raise ValueError('حجم فایل از سقف مجاز بیشتر است.')
        upload = AssembledUpload(
            tmp.name,
            meta['name'],
            meta.get('content_type') or '',
            written,
        )
        try:
            return save_upload(
                upload,
                folder='voice',
                max_bytes=voice_upload_limit(),
            )
        finally:
            upload.close()
    finally:
        Path(tmp.name).unlink(missing_ok=True)
        _cleanup(upload_id, chunk_count)
