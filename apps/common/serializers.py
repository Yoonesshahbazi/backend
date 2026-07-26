from rest_framework import serializers

from apps.common.models import BlogPost, SitePage, TrustedSite


class SitePageSerializer(serializers.ModelSerializer):
    class Meta:
        model = SitePage
        fields = ('key', 'title', 'body_html', 'updated_at')
        read_only_fields = ('key', 'updated_at')


class TrustedSiteSerializer(serializers.ModelSerializer):
    class Meta:
        model = TrustedSite
        fields = (
            'id',
            'name',
            'name_fa',
            'url',
            'feed_url',
            'is_active',
            'sort_order',
            'last_crawled_at',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('last_crawled_at', 'created_at', 'updated_at')
        extra_kwargs = {
            'feed_url': {'required': False, 'allow_blank': True},
            'name_fa': {'required': False, 'allow_blank': True},
        }


class BlogPostListSerializer(serializers.ModelSerializer):
    site_name = serializers.CharField(source='trusted_site.name', read_only=True, default='')
    site_name_fa = serializers.CharField(
        source='trusted_site.name_fa', read_only=True, default=''
    )
    site_id = serializers.CharField(source='trusted_site_id', read_only=True, default='')

    class Meta:
        model = BlogPost
        fields = (
            'slug',
            'title',
            'title_fa',
            'excerpt',
            'excerpt_fa',
            'cover_image',
            'source_url',
            'published_at',
            'is_published',
            'site_id',
            'site_name',
            'site_name_fa',
            'crawled_at',
        )


class BlogPostDetailSerializer(BlogPostListSerializer):
    class Meta(BlogPostListSerializer.Meta):
        fields = BlogPostListSerializer.Meta.fields + (
            'body',
            'body_fa',
            'updated_at',
        )


class BlogPostAdminSerializer(serializers.ModelSerializer):
    site_name = serializers.CharField(source='trusted_site.name', read_only=True, default='')

    class Meta:
        model = BlogPost
        fields = (
            'id',
            'slug',
            'trusted_site',
            'site_name',
            'source_url',
            'title',
            'title_fa',
            'excerpt',
            'excerpt_fa',
            'body',
            'body_fa',
            'cover_image',
            'published_at',
            'is_published',
            'crawled_at',
            'updated_at',
        )
        read_only_fields = ('id', 'crawled_at', 'updated_at', 'site_name')
