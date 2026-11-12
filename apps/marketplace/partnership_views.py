"""Public partnership application + helpers for activate."""
from __future__ import annotations

import re
import unicodedata
from urllib.parse import urlparse

from django.utils.text import slugify
from rest_framework import permissions, serializers, status, views
from rest_framework.response import Response

from apps.marketplace.models import PartnershipRequest, Store
from apps.marketplace.telegram_crawl.sync import normalize_username

ALLOWED_CONSOLES = set(PartnershipRequest.CONSOLE_CHOICES)


def normalize_phone(value: str) -> str:
    s = str(value or '').strip().replace(' ', '')
    # Persian / Arabic digits → ASCII
    trans = str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩', '01234567890123456789')
    s = s.translate(trans)
    return s


def website_host(url: str) -> str:
    """Bare hostname for a shop site, without scheme, port, path, or www."""
    raw = (url or '').strip()
    if not raw:
        return ''
    if not raw.startswith(('http://', 'https://')):
        raw = f'https://{raw}'
    host = (urlparse(raw).hostname or '').lower()
    if host.startswith('www.'):
        host = host[4:]
    return host


def match_store_for_partnership(store_name: str, website: str = ''):
    """
    Reuse a crawler store when a referral signup is for the same shop.

    Match order: exact id, slug of the store name, id of the website label,
    then the same host on url / origin_url. Avoids a second row that would
    drop the shop out of the inventory sync list.
    """
    name = (store_name or '').strip()
    if name:
        hit = Store.objects.filter(id__iexact=name).first()
        if hit:
            return hit
        natural_id = slugify(name, allow_unicode=False)[:48]
        if natural_id:
            hit = Store.objects.filter(id=natural_id).first()
            if hit:
                return hit
    host = website_host(website)
    if not host:
        return None
    label = slugify(host.split('.')[0], allow_unicode=False)[:48]
    if label:
        hit = Store.objects.filter(id=label).first()
        if hit:
            return hit
    for store in Store.objects.only('id', 'url', 'origin_url'):
        if website_host(store.url) == host or website_host(store.origin_url) == host:
            return store
    return None


def unique_store_slug(store_name: str, website: str = '') -> str:
    base = slugify(store_name, allow_unicode=False)
    if not base and website:
        host = re.sub(r'^https?://', '', website.strip(), flags=re.I)
        host = host.split('/')[0].split(':')[0]
        host = re.sub(r'^www\.', '', host, flags=re.I)
        base = slugify(host.split('.')[0] if host else '', allow_unicode=False)
    if not base:
        # Fallback: transliterate leftovers then hash-ish
        folded = unicodedata.normalize('NFKD', store_name or 'partner')
        ascii_only = ''.join(c for c in folded if ord(c) < 128)
        base = slugify(ascii_only) or 'partner'
    base = base[:48] or 'partner'
    candidate = base
    n = 2
    while Store.objects.filter(id=candidate).exists():
        candidate = f'{base}-{n}'[:64]
        n += 1
    return candidate


class PartnershipCreateSerializer(serializers.Serializer):
    kind = serializers.ChoiceField(choices=['online', 'physical'])
    representative_name = serializers.CharField(max_length=128)
    phone = serializers.CharField(max_length=32)
    store_name = serializers.CharField(max_length=128)
    website = serializers.CharField(required=False, allow_blank=True, max_length=500)
    telegram_channel = serializers.CharField(required=False, allow_blank=True, max_length=128)
    postal_address = serializers.CharField(required=False, allow_blank=True)
    delivery_days = serializers.IntegerField(min_value=1, max_value=60)
    consoles = serializers.ListField(
        child=serializers.CharField(max_length=32),
        allow_empty=False,
    )
    terms_accepted = serializers.BooleanField()

    def validate_phone(self, value):
        phone = normalize_phone(value)
        digits = re.sub(r'\D', '', phone)
        if len(digits) < 10:
            raise serializers.ValidationError('شماره تلفن معتبر نیست.')
        return phone

    def validate_consoles(self, value):
        cleaned = []
        for c in value or []:
            key = str(c).strip().lower().replace(' ', '_').replace('-', '_')
            if key in ('xbox_series_x', 'xbox_serie_x', 'xboxseriesx'):
                key = 'xbox_series_x'
            if key in ('nintendo_switch', 'switch'):
                key = 'nintendo_switch'
            if key not in ALLOWED_CONSOLES:
                raise serializers.ValidationError(f'کنسول نامعتبر: {c}')
            if key not in cleaned:
                cleaned.append(key)
        if not cleaned:
            raise serializers.ValidationError('حداقل یک کنسول را انتخاب کنید.')
        return cleaned

    def validate_terms_accepted(self, value):
        if not value:
            raise serializers.ValidationError('پذیرش قوانین الزامی است.')
        return value

    def validate_telegram_channel(self, value):
        user = normalize_username(value or '')
        if not user:
            return ''
        if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{3,31}', user):
            raise serializers.ValidationError(
                'آیدی کانال تلگرام معتبر نیست (مثلاً @coremega_game).'
            )
        return user

    def validate(self, attrs):
        kind = attrs['kind']
        website = (attrs.get('website') or '').strip()
        address = (attrs.get('postal_address') or '').strip()
        tg = (attrs.get('telegram_channel') or '').strip()
        if kind == 'online':
            if not website:
                raise serializers.ValidationError({'website': 'آدرس سایت الزامی است.'})
            if not website.startswith(('http://', 'https://')):
                website = f'https://{website}'
            attrs['website'] = website
        else:
            if website and not website.startswith(('http://', 'https://')):
                website = f'https://{website}'
            attrs['website'] = website
            if not address:
                raise serializers.ValidationError(
                    {'postal_address': 'آدرس پستی برای فروشگاه حضوری الزامی است.'}
                )
            if not tg:
                raise serializers.ValidationError(
                    {'telegram_channel': 'آیدی کانال تلگرام برای فروشگاه حضوری الزامی است.'}
                )
        attrs['postal_address'] = address
        attrs['telegram_channel'] = tg
        attrs['representative_name'] = attrs['representative_name'].strip()
        attrs['store_name'] = attrs['store_name'].strip()
        attrs['delivery_days'] = int(attrs['delivery_days'])
        return attrs


class PartnershipCreateView(views.APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        ser = PartnershipCreateSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        data = ser.validated_data
        req = PartnershipRequest.objects.create(
            kind=data['kind'],
            representative_name=data['representative_name'],
            phone=data['phone'],
            store_name=data['store_name'],
            website=data.get('website') or '',
            telegram_channel=data.get('telegram_channel') or '',
            postal_address=data.get('postal_address') or '',
            delivery_days=data.get('delivery_days'),
            consoles=data['consoles'],
            terms_accepted=True,
            status=PartnershipRequest.STATUS_PENDING,
        )
        return Response(
            {
                'id': req.id,
                'message': 'درخواست همکاری با موفقیت ثبت شد. به‌زودی با شما تماس می‌گیریم.',
            },
            status=status.HTTP_201_CREATED,
        )
