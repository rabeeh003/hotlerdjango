from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'subscriptions'

router = DefaultRouter()
router.register('plans', views.SubscriptionPlanViewSet, basename='subscriptionplan')
router.register('transactions', views.SubscriptionTransactionViewSet, basename='subscriptiontransaction')
router.register('next-plans', views.NextPlanViewSet, basename='nextplan')

urlpatterns = [
    path('', include(router.urls)),
]