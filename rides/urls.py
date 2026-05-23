from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import RideEventViewSet, RideViewSet, UserViewSet

router = DefaultRouter()
router.register('users', UserViewSet)
router.register('rides', RideViewSet)
router.register('ride-events', RideEventViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
