"""HTTP helpers for store scraping (cookie challenge bypass)."""
from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from .throttle import polite_pause, throttle

UA = (
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
    'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
)

_cookie_jar: dict[str, str] = {}


def sleep(ms: float) -> None:
    """Fixed sleep (legacy). Prefer polite_pause() for crawl pacing."""
    time.sleep(ms / 1000.0)


def origin_of(url: str) -> str:
    parsed = urllib.parse.urlparse(url)
    return f'{parsed.scheme}://{parsed.netloc}'


def _raw_fetch(url: str, extra_headers: dict[str, str] | None = None) -> tuple[int, str, str]:
    origin = origin_of(url)
    headers = {
        'User-Agent': UA,
        'Accept': '*/*',
        **(extra_headers or {}),
    }
    if origin in _cookie_jar:
        headers['Cookie'] = _cookie_jar[origin]

    req = urllib.request.Request(url, headers=headers, method='GET')
    try:
        with urllib.request.urlopen(req, timeout=45) as res:
            text = res.read().decode('utf-8', errors='replace')
            return res.status, text, origin
    except urllib.error.HTTPError as e:
        text = e.read().decode('utf-8', errors='replace') if e.fp else ''
        return e.code, text, origin


def ensure_cookie(origin: str) -> bool:
    _, text, _ = _raw_fetch(origin + '/')
    m = re.search(r'hval = "([^"]+)"', text)
    if m:
        _cookie_jar[origin] = f'_dgjsc={m.group(1)}'
        return True
    return False


def fetch_text(url: str) -> str:
    status, text, origin = _raw_fetch(url)
    if (
        status == 200
        and 'Redirecting...' in text
        and '_dgjsc' in text
        and 'hval' in text
    ):
        m = re.search(r'hval = "([^"]+)"', text)
        if m:
            _cookie_jar[origin] = f'_dgjsc={m.group(1)}'
        status, text, origin = _raw_fetch(url)

    if status >= 400:
        throttle.after_error(status)
        polite_pause(1.4)
        raise RuntimeError(f'HTTP {status}')

    if 'Redirecting...' in text and 'hval' in text:
        ensure_cookie(origin)
        status, text, _ = _raw_fetch(url)
        if status >= 400:
            throttle.after_error(status)
            polite_pause(1.4)
            raise RuntimeError(f'HTTP {status}')
    throttle.after_ok()
    return text


def fetch_json(url: str) -> Any:
    text = fetch_text(url)
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise RuntimeError(f'Invalid JSON from {url}') from e
