from datetime import timedelta

from django.db.models import Prefetch
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework import viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.filters import OrderingFilter
from rest_framework.pagination import PageNumberPagination

from .filters import RideFilter
from .models import Ride, RideEvent, User
from .serializers import RideEventSerializer, RideSerializer, UserSerializer



class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer


class RideEventViewSet(viewsets.ModelViewSet):
    queryset = RideEvent.objects.select_related('ride')
    serializer_class = RideEventSerializer


@extend_schema_view(
    list=extend_schema(
        parameters=[
            OpenApiParameter('status', str, description='Filter by ride status (en-route, pickup, drop-off)'),
            OpenApiParameter('rider_email', str, description='Filter by rider email'),
            OpenApiParameter('ordering', str, description='Sort by pickup_time (e.g. pickup_time, -pickup_time)'),
            OpenApiParameter('sort_latitude', float, description='Latitude for distance sorting'),
            OpenApiParameter('sort_longitude', float, description='Longitude for distance sorting'),
            OpenApiParameter(
                'sort_distance',
                str,
                enum=['asc', 'desc'],
                description='Distance sort direction (default: asc)',
            ),
            OpenApiParameter('page', int, description='Page number'),
        ],
    ),
)
class RideViewSet(viewsets.ModelViewSet):
    queryset = Ride.objects.select_related('rider', 'driver')
    serializer_class = RideSerializer
    pagination_class = PageNumberPagination
    filterset_class = RideFilter
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    ordering_fields = ['pickup_time']
    ordering = ['pickup_time']

    def filter_queryset(self, queryset):
        queryset = DjangoFilterBackend().filter_queryset(self.request, queryset, self)
        if not self.request.query_params.get('sort_latitude'):
            queryset = OrderingFilter().filter_queryset(self.request, queryset, self)
        return queryset

    def get_queryset(self):
        since = timezone.now() - timedelta(hours=24)
        todays_events = RideEvent.objects.filter(created_at__gte=since).order_by('created_at')

        queryset = self.queryset.prefetch_related(
            Prefetch('ride_events', queryset=todays_events, to_attr='todays_ride_events'),
        )

        sort_lat = self.request.query_params.get('sort_latitude')
        sort_long = self.request.query_params.get('sort_longitude')
        if sort_lat or sort_long:
            if not sort_lat or not sort_long:
                raise ValidationError(
                    'Both sort_latitude and sort_longitude are required for distance sorting.'
                )
            try:
                lat = float(sort_lat)
                lon = float(sort_long)
            except ValueError as exc:
                raise ValidationError('sort_latitude and sort_longitude must be numbers.') from exc
            queryset = queryset.annotate_distance(lat, lon)
            direction = self.request.query_params.get('sort_distance', 'asc').lower()
            order_field = 'distance_km' if direction == 'asc' else '-distance_km'
            queryset = queryset.order_by(order_field)

        return queryset
