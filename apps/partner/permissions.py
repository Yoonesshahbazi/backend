from rest_framework.permissions import BasePermission

from apps.marketplace.models import StorePartnerAccess


class IsStorePartner(BasePermission):
    """Authenticated user with active StorePartnerAccess."""

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        access = (
            StorePartnerAccess.objects.select_related('store')
            .filter(user=user, is_active=True)
            .first()
        )
        if not access:
            return False
        request.partner_access = access
        request.partner_store = access.store
        return True
