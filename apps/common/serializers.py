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
    site_name = serializers.SerializerMethodField()
    site_name_fa = serializers.SerializerMethodField()
    site_id = serializers.CharField(source='trusted_site_id', read_only=True, default='')

    def get_site_name(self, obj):
        if obj.trusted_site_id:
            return obj.trusted_site.name or ''
        from apps.common.seo_blog_posts import is_original_source_url

        if is_original_source_url(obj.source_url):
            return 'Coremega'
        return ''

    def get_site_name_fa(self, obj):
        if obj.trusted_site_id:
            return obj.trusted_site.name_fa or obj.trusted_site.name or ''
        from apps.common.seo_blog_posts import is_original_source_url

        if is_original_source_url(obj.source_url):
            return 'کورمگا'
        return ''

    class Meta:
        model = BlogPost
        fields = (
            'slug',
            'title',
            'title_fa',
            'excerpt',
            'excerpt_fa',
            'cover_image',
            'voice_url',
            'source_url',
            'published_at',
            'is_published',
            'is_indexable',
            'related_game_id',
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
    cover_image = serializers.CharField(allow_blank=True, required=False, max_length=1000)
    voice_url = serializers.CharField(allow_blank=True, required=False, max_length=20000)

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
            'voice_url',
            'published_at',
            'is_published',
            'is_indexable',
            'related_game_id',
            'admin_edited',
            'crawled_at',
            'updated_at',
        )
        read_only_fields = ('id', 'crawled_at', 'updated_at', 'site_name')
        extra_kwargs = {
            'slug': {'allow_unicode': True, 'max_length': 220},
        }
