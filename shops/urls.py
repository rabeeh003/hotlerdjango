from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'shops'

router = DefaultRouter()
router.register('categories', views.BusinessCategoryViewSet, basename='businesscategory')
router.register('shops', views.ShopViewSet, basename='shop')

urlpatterns = [
    path('', include(router.urls)),
]