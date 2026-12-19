from django.contrib.auth import get_user_model
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .filters import EventFilter
from .models import Category, Event
from .permissions import IsOrganizerOrReadOnly
from .serializers import (CategorySerializer, EventSerializer,
                          RegisterSerializer, UserSerializer)

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """POST /api/auth/register/  – sign up with email + password."""
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class MeView(generics.RetrieveAPIView):
    """GET /api/auth/me/ – the logged-in user."""
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    lookup_field = "slug"
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


class EventViewSet(viewsets.ModelViewSet):
    """
    GET    /api/events/          list (filter: ?category=web-dev&min_price=&max_price=&search=&ordering=)
    POST   /api/events/          create
    GET    /api/events/{id}/     retrieve
    PUT    /api/events/{id}/     update
    PATCH  /api/events/{id}/     partial update
    DELETE /api/events/{id}/     delete
    """
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOrganizerOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = EventFilter
    search_fields = ["title", "description", "location"]
    ordering_fields = ["start_date", "price", "title"]

    def get_queryset(self):
        # Optimised queryset from the custom manager (no N+1)
        return Event.objects.active_with_details()

    def perform_create(self, serializer):
        serializer.save(organizer=self.request.user)

    def perform_destroy(self, instance):
        instance.delete()

    @action(detail=False, methods=["get"], url_path="affordable")
    def affordable(self, request):
        """price < 50 OR category 'web-dev' (Q objects)."""
        qs = self.get_queryset().cheap_or_webdev()
        return Response(self.get_serializer(qs, many=True).data)

    @action(detail=False, methods=["get"], url_path="over-capacity")
    def over_capacity(self, request):
        """attendees > max_capacity (F expression)."""
        qs = self.get_queryset().over_capacity()
        return Response(self.get_serializer(qs, many=True).data)

    @action(detail=True, methods=["post"], url_path="register",
            permission_classes=[permissions.IsAuthenticated])
    def register(self, request, pk=None):
        event = self.get_object()
        event.attendees.add(request.user)
        return Response({"detail": "Registered."}, status=status.HTTP_200_OK)
