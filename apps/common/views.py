from rest_framework import generics, permissions, views
from rest_framework.response import Response

from apps.common.about_default import ABOUT_BODY_HTML, ABOUT_TITLE
from apps.common.models import BlogPost, SitePage
from apps.common.serializers import (
    BlogPostDetailSerializer,
    BlogPostListSerializer,
    SitePageSerializer,
)


class SitePageDetailView(generics.RetrieveAPIView):
    """Public: fetch a content page by key (defaults to seeded about copy)."""

    serializer_class = SitePageSerializer
    lookup_field = 'key'
    queryset = SitePage.objects.all()
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def get_object(self):
        key = self.kwargs.get('key')
        obj = SitePage.objects.filter(key=key).first()
        if obj:
            return obj
        if key == 'about':
            return SitePage(key='about', title=ABOUT_TITLE, body_html=ABOUT_BODY_HTML)
        return super().get_object()


class BlogPostListView(generics.ListAPIView):
    """Public published blog posts (newest first). Posts are kept; never auto-pruned."""

    serializer_class = BlogPostListSerializer
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def get_queryset(self):
        from apps.common.seo_blog_posts import SEO_CAMPAIGN_SLUGS

        return (
            BlogPost.objects.filter(is_published=True)
            .exclude(slug__in=SEO_CAMPAIGN_SLUGS)
            .select_related('trusted_site')
            .order_by('-published_at', '-crawled_at')
        )


class BlogPostDetailView(generics.RetrieveAPIView):
    serializer_class = BlogPostDetailSerializer
    lookup_field = 'slug'
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def get_queryset(self):
        return BlogPost.objects.filter(is_published=True).select_related('trusted_site')


class BlogHomeTeaserView(views.APIView):
    """Four latest posts for the homepage tile grid."""

    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def get(self, request):
        # Homepage teaser stays crawl news — SEO pillars live under /blog guides.
        from apps.common.seo_blog_posts import ORIGINAL_SOURCE_PREFIX

        qs = (
            BlogPost.objects.filter(is_published=True)
            .exclude(source_url__startswith=ORIGINAL_SOURCE_PREFIX)
            .select_related('trusted_site')
            .order_by('-published_at', '-crawled_at')[:4]
        )
        return Response(BlogPostListSerializer(qs, many=True).data)
