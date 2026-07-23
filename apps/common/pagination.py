from rest_framework.pagination import PageNumberPagination


class SitePagination(PageNumberPagination):
    """Public storefront lists — 10 items per page."""

    page_size = 10
    page_query_param = 'page'
    page_size_query_param = 'page_size'
    max_page_size = 50


class AdminPagination(PageNumberPagination):
    """Admin panel lists — 20 items per page."""

    page_size = 20
    page_query_param = 'page'
    page_size_query_param = 'page_size'
    max_page_size = 500
