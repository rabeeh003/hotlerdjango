from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    RoomCategoryViewSet, RoomAmenityViewSet, RoomViewSet,
    GuestViewSet, BookingViewSet, LoginSessionViewSet
)

router = DefaultRouter()
router.register(r'categories', RoomCategoryViewSet, basename='room-category')
router.register(r'amenities', RoomAmenityViewSet, basename='room-amenity')
router.register(r'rooms', RoomViewSet, basename='room')
router.register(r'guests', GuestViewSet, basename='guest')
router.register(r'bookings', BookingViewSet, basename='booking')
router.register(r'login-sessions', LoginSessionViewSet, basename='login-session')

urlpatterns = [
    path('api/rooms/', include(router.urls)),
]