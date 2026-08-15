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
    """Public published blog posts (newest first). Junk crawl is unpublished."""

    serializer_class = BlogPostListSerializer
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def get_queryset(self):
        from apps.common.services_blog import public_blog_list_qs

        return public_blog_list_qs()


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
        from apps.common.services_blog import public_blog_list_qs
        from apps.common.seo_blog_posts import ORIGINAL_SOURCE_PREFIX

        qs = public_blog_list_qs().exclude(
            source_url__startswith=ORIGINAL_SOURCE_PREFIX
        )[:4]
        return Response(BlogPostListSerializer(qs, many=True).data)


class HealthView(views.APIView):
    """Liveness for PaaS probes (Arvan container / load balancer)."""

    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def get(self, request):
        return Response({'ok': True})
