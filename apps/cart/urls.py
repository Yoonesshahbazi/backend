from django.urls import path
from .views import CartOptimizeView

urlpatterns = [
    path('cart/optimize/', CartOptimizeView.as_view(), name='cart-optimize'),
]
