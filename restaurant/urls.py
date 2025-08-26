from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    FoodCategoryViewSet, FoodItemViewSet, TableViewSet,
    OrderViewSet, OrderItemViewSet, StockMovementViewSet
)

router = DefaultRouter()
router.register(r'categories', FoodCategoryViewSet, basename='food-category')
router.register(r'items', FoodItemViewSet, basename='food-item')
router.register(r'tables', TableViewSet, basename='table')
router.register(r'orders', OrderViewSet, basename='order')
router.register(r'order-items', OrderItemViewSet, basename='order-item')
router.register(r'stock-movements', StockMovementViewSet, basename='stock-movement')

urlpatterns = [
    path('api/restaurant/', include(router.urls)),
]