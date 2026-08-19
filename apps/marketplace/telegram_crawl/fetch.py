"""Fetch public Telegram channel previews from t.me/s/{username}."""

from __future__ import annotations

import logging
import os
import re
from dataclasses import dataclass, field
from typing import Optional
from urllib.parse import quote, urljoin

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

UA = (
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
    'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
)


@dataclass
class TgPost:
    message_id: int
    text: str
    html: str
    photo_url: str = ''
    post_url: str = ''


@dataclass
class TgChannelPage:
    username: str
    title: str = ''
    logo_url: str = ''
    posts: list[TgPost] = field(default_factory=list)
    next_before: Optional[int] = None


_TME_HOST_RE = re.compile(r'^https://t\.me/', re.I)


def _proxy_settings() -> tuple[str, str]:
    """Optional Railway proxy when t.me is unreachable (e.g. Arvan)."""
    base = (os.environ.get('TELEGRAM_FETCH_PROXY_URL') or '').strip().rstrip('/')
    token = (os.environ.get('TELEGRAM_FETCH_PROXY_TOKEN') or '').strip()
    if not token:
        token = (os.environ.get('CRAWL_TRIGGER_TOKEN') or '').strip()
    return base, token


def _request_target(url: str) -> tuple[str, dict[str, str]]:
    """Return URL + extra headers for fetch (direct t.me or proxy)."""
    proxy_base, proxy_token = _proxy_settings()
    if proxy_base and _TME_HOST_RE.match(url):
        headers: dict[str, str] = {}
        if proxy_token:
            headers['X-Tme-Proxy-Token'] = proxy_token
        return f'{proxy_base}?url={quote(url, safe="")}', headers
    return url, {}


def _abs_url(url: str) -> str:
    u = (url or '').strip()
    if not u:
        return ''
    if u.startswith('//'):
        return f'https:{u}'
    if u.startswith('http://') or u.startswith('https://'):
        return u
    return urljoin('https://t.me/', u.lstrip('/'))


def fetch_channel_page(
    username: str,
    *,
    before: Optional[int] = None,
    timeout: float = 30.0,
) -> TgChannelPage:
    user = username.strip().lstrip('@')
    url = f'https://t.me/s/{user}'
    if before:
        url = f'{url}?before={before}'

    target_url, proxy_headers = _request_target(url)
    headers = {'User-Agent': UA, 'Accept-Language': 'en,fa;q=0.8', **proxy_headers}
    resp = requests.get(
        target_url,
        headers=headers,
        timeout=timeout,
        allow_redirects=True,
    )
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, 'html.parser')

    title = ''
    og_title = soup.find('meta', property='og:title')
    if og_title and og_title.get('content'):
        title = og_title['content'].strip()

    logo_url = ''
    og_image = soup.find('meta', property='og:image')
    if og_image and og_image.get('content'):
        logo_url = _abs_url(og_image['content'])

    posts: list[TgPost] = []
    for wrap in soup.select('.tgme_widget_message_wrap'):
        msg = wrap.select_one('.tgme_widget_message')
        if not msg:
            continue
        data_post = msg.get('data-post') or ''
        # gameparadise_official/39624
        mid = 0
        m = re.search(r'/(\d+)$', data_post)
        if m:
            mid = int(m.group(1))

        text_el = msg.select_one('.tgme_widget_message_text')
        text = text_el.get_text('\n', strip=True) if text_el else ''
        html = str(text_el) if text_el else ''

        photo_url = ''
        photo = msg.select_one('a.tgme_widget_message_photo_wrap')
        if photo and photo.get('style'):
            sm = re.search(r"url\('([^']+)'\)", photo['style'])
            if sm:
                photo_url = _abs_url(sm.group(1))
        if not photo_url:
            img = msg.select_one('.tgme_widget_message_photo_wrap, .tgme_widget_message_photo img')
            # background style already handled; try data-src
            if img and img.get('src'):
                photo_url = _abs_url(img['src'])

        post_url = f'https://t.me/{data_post}' if data_post else ''
        if mid or text:
            posts.append(
                TgPost(
                    message_id=mid,
                    text=text,
                    html=html,
                    photo_url=photo_url,
                    post_url=post_url,
                )
            )

    next_before = None
    prev = soup.select_one('link[rel="prev"]')
    if prev and prev.get('href'):
        bm = re.search(r'before=(\d+)', prev['href'])
        if bm:
            next_before = int(bm.group(1))

    return TgChannelPage(
        username=user,
        title=title,
        logo_url=logo_url,
        posts=posts,
        next_before=next_before,
    )


def fetch_recent_posts(
    username: str,
    *,
    max_pages: int = 3,
    timeout: float = 30.0,
) -> TgChannelPage:
    """Fetch several preview pages (newest first)."""
    first = fetch_channel_page(username, timeout=timeout)
    seen = {p.message_id for p in first.posts if p.message_id}
    before = first.next_before
    pages = 1
    while before and pages < max_pages:
        page = fetch_channel_page(username, before=before, timeout=timeout)
        pages += 1
        for p in page.posts:
            if p.message_id and p.message_id in seen:
                continue
            if p.message_id:
                seen.add(p.message_id)
            first.posts.append(p)
        before = page.next_before
        if not page.posts:
            break
    if not first.title and first.posts:
        first.title = username
    return first
