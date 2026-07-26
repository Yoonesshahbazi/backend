"""Crawl public Telegram shop channels into physical-store inventory."""

__all__ = [
    'crawl_all_channels',
    'crawl_channel',
    'ensure_default_telegram_channels',
]


def __getattr__(name: str):
    if name in __all__:
        from apps.marketplace.telegram_crawl import sync as _sync

        return getattr(_sync, name)
    raise AttributeError(f'module {__name__!r} has no attribute {name!r}')
