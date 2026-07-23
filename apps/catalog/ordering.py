"""Shared catalog ordering for site + admin (single source of truth)."""
from django.db.models import Case, Count, F, IntegerField, Min, Q, Value, When

from apps.catalog.models import Game


def annotate_catalog_sort(qs=None):
    """
    Sort rules (site & admin):
      1) In-stock games first, out-of-stock after
      2) Among in-stock: lowest best price first
      3) Title as stable tie-breaker
    """
    if qs is None:
        qs = Game.objects.all()
    return qs.annotate(
        stock_count=Count('offers', filter=Q(offers__in_stock=True)),
        min_price=Min('offers__price', filter=Q(offers__in_stock=True)),
        has_stock=Case(
            When(stock_count__gt=0, then=Value(0)),
            default=Value(1),
            output_field=IntegerField(),
        ),
    )


def catalog_ordered(qs=None):
    return annotate_catalog_sort(qs).order_by(
        'has_stock',
        F('min_price').asc(nulls_last=True),
        'title',
    )
