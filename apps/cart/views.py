from rest_framework import permissions, views, response, status
from .services import optimize_cart


class CartOptimizeView(views.APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        items = request.data.get('items') or request.data.get('cartItems') or []
        if not isinstance(items, list):
            return response.Response(
                {'detail': 'items must be a list'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        result = optimize_cart(items)
        return response.Response(result)
