from django.core.management.base import BaseCommand

from apps.common.seo_blog_posts import ensure_seo_blog_posts


class Command(BaseCommand):
    help = 'Upsert original SEO pillar blog posts (legal-account guides).'

    def handle(self, *args, **options):
        def log(msg: str):
            self.stdout.write(str(msg))

        summary = ensure_seo_blog_posts(log=log)
        self.stdout.write(
            self.style.SUCCESS(
                f"SEO blog posts: created={summary['created']} "
                f"updated={summary['updated']} total={summary['total']}"
            )
        )
