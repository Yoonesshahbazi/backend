"""Public review create + like/dislike vote."""
from __future__ import annotations

from django.db import transaction
from django.db.models import F
from django.utils import timezone
from rest_framework import permissions, status, views
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from apps.catalog.models import Game
from apps.common.authentication import (
    CookieTokenAuthentication,
    OptionalTokenAuthentication,
)
from apps.marketplace.models import Store
from apps.reviews.models import ReviewVote, StoreReview


def _author_name(user) -> str:
    if not user or not getattr(user, 'is_authenticated', False):
        return 'کاربر'
    first = (getattr(user, 'first_name', '') or '').strip()
    last = (getattr(user, 'last_name', '') or '').strip()
    full = f'{first} {last}'.strip()
    if full:
        return full[:64]
    return (user.username or 'کاربر')[:64]


def serialize_review(review: StoreReview, my_vote: int | None = None) -> dict:
    return {
        'id': review.id,
        'store_id': review.store_id,
        'store_name': (
            (review.store.name_fa or review.store.name) if review.store_id else ''
        ),
        'game_id': review.game_id or '',
        'parent_id': review.parent_id,
        'author': review.author,
        'text': review.text,
        'date': review.date_label
        or (
            timezone.localtime(review.created_at).strftime('%Y-%m-%d')
            if review.created_at
            else ''
        ),
        'likes_count': max(0, int(review.likes_count or 0)),
        'dislikes_count': max(0, int(review.dislikes_count or 0)),
        'my_vote': my_vote,
        'created_at': review.created_at.isoformat() if review.created_at else None,
    }


class ReviewCreateView(views.APIView):
    """Authenticated users post a comment (or reply) about a game + store."""

    permission_classes = [permissions.IsAuthenticated]
    authentication_classes = [CookieTokenAuthentication]

    def post(self, request):
        game_id = (
            request.data.get('gameId')
            or request.data.get('game_id')
            or request.data.get('game')
            or ''
        )
        store_id = (
            request.data.get('storeId')
            or request.data.get('store_id')
            or request.data.get('store')
            or ''
        )
        text = (request.data.get('text') or '').strip()
        parent_raw = (
            request.data.get('parentId')
            or request.data.get('parent_id')
            or request.data.get('parent')
        )

        if not game_id:
            return Response({'detail': 'gameId is required'}, status=400)
        if not store_id:
            return Response({'detail': 'storeId is required'}, status=400)
        if len(text) < 3:
            return Response({'detail': 'متن نظر خیلی کوتاه است'}, status=400)
        if len(text) > 4000:
            return Response({'detail': 'متن نظر خیلی بلند است'}, status=400)

        game = Game.objects.filter(id=game_id).first()
        if not game:
            return Response({'detail': 'game not found'}, status=404)
        store = Store.objects.filter(id=store_id, is_active=True).first()
        if not store:
            return Response({'detail': 'store not found'}, status=404)

        parent = None
        if parent_raw not in (None, ''):
            try:
                parent = StoreReview.objects.filter(
                    id=int(parent_raw),
                    is_published=True,
                ).select_related('store', 'game').first()
            except (TypeError, ValueError):
                parent = None
            if not parent:
                return Response({'detail': 'parent comment not found'}, status=404)
            if parent.game_id and parent.game_id != game.id:
                game = parent.game
            if parent.store_id:
                store = parent.store
            if parent.parent_id:
                parent = parent.parent

        review = StoreReview.objects.create(
            store=store,
            game=game,
            user=request.user,
            parent=parent,
            author=_author_name(request.user),
            rating=0,
            text=text,
            date_label=timezone.localdate().isoformat(),
            is_published=True,
        )
        review = StoreReview.objects.select_related('store').get(pk=review.pk)
        return Response(serialize_review(review), status=status.HTTP_201_CREATED)


class ReviewVoteView(views.APIView):
    """Like/dislike — AllowAny; one vote per visitor_key per review."""

    permission_classes = [permissions.AllowAny]
    # Stale tokens must not 401 this public endpoint.
    authentication_classes = [OptionalTokenAuthentication]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'like'

    def post(self, request, pk):
        review = StoreReview.objects.filter(id=pk, is_published=True).first()
        if not review:
            return Response({'detail': 'review not found'}, status=404)

        raw = (
            request.data.get('vote')
            or request.data.get('value')
            or request.data.get('action')
            or ''
        )
        raw = str(raw).strip().lower()
        if raw in ('like', 'up', '1', '+1'):
            new_vote = ReviewVote.VOTE_LIKE
        elif raw in ('dislike', 'down', '-1'):
            new_vote = ReviewVote.VOTE_DISLIKE
        else:
            return Response({'detail': 'vote must be like or dislike'}, status=400)

        visitor_key = (
            request.data.get('visitorKey')
            or request.data.get('visitor_key')
            or ''
        )
        visitor_key = str(visitor_key).strip()[:64]
        user = request.user if getattr(request.user, 'is_authenticated', False) else None
        if user:
            visitor_key = f'user:{user.id}'
        if not visitor_key or len(visitor_key) < 8:
            return Response({'detail': 'visitorKey is required'}, status=400)

        with transaction.atomic():
            existing = (
                ReviewVote.objects.select_for_update()
                .filter(review=review, visitor_key=visitor_key)
                .first()
            )
            if existing:
                if existing.vote == new_vote:
                    if existing.vote == ReviewVote.VOTE_LIKE:
                        StoreReview.objects.filter(pk=review.pk).update(
                            likes_count=F('likes_count') - 1
                        )
                    else:
                        StoreReview.objects.filter(pk=review.pk).update(
                            dislikes_count=F('dislikes_count') - 1
                        )
                    existing.delete()
                    my_vote = None
                else:
                    if existing.vote == ReviewVote.VOTE_LIKE:
                        StoreReview.objects.filter(pk=review.pk).update(
                            likes_count=F('likes_count') - 1,
                            dislikes_count=F('dislikes_count') + 1,
                        )
                    else:
                        StoreReview.objects.filter(pk=review.pk).update(
                            likes_count=F('likes_count') + 1,
                            dislikes_count=F('dislikes_count') - 1,
                        )
                    existing.vote = new_vote
                    existing.user = user
                    existing.save(update_fields=['vote', 'user', 'updated_at'])
                    my_vote = new_vote
            else:
                ReviewVote.objects.create(
                    review=review,
                    vote=new_vote,
                    visitor_key=visitor_key,
                    user=user,
                )
                if new_vote == ReviewVote.VOTE_LIKE:
                    StoreReview.objects.filter(pk=review.pk).update(
                        likes_count=F('likes_count') + 1
                    )
                else:
                    StoreReview.objects.filter(pk=review.pk).update(
                        dislikes_count=F('dislikes_count') + 1
                    )
                my_vote = new_vote

            StoreReview.objects.filter(pk=review.pk, likes_count__lt=0).update(
                likes_count=0
            )
            StoreReview.objects.filter(pk=review.pk, dislikes_count__lt=0).update(
                dislikes_count=0
            )

        review.refresh_from_db()
        review = StoreReview.objects.select_related('store').get(pk=review.pk)
        return Response(serialize_review(review, my_vote=my_vote))
