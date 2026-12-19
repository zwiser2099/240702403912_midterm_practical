from decimal import Decimal, InvalidOperation

from django.db import models
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticatedOrReadOnly

from .models import Event
from .serializers import EventSerializer


class EventViewSet(viewsets.ModelViewSet):
    serializer_class = EventSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        queryset = Event.objects.active_with_details()

        category = self.request.query_params.get("category")
        if category:
            queryset = queryset.filter(category__slug=category)

        is_active = self.request.query_params.get("is_active")
        if is_active is not None:
            if is_active.lower() not in ("true", "false"):
                raise ValidationError({
                    "is_active": "Use true or false.",
                })
            queryset = queryset.filter(
                is_active=is_active.lower() == "true"
            )

        min_price = self.request.query_params.get("min_price")
        if min_price:
            try:
                queryset = queryset.filter(
                    price__gte=Decimal(min_price)
                )
            except InvalidOperation:
                raise ValidationError({
                    "min_price": "Enter a valid decimal number.",
                })

        max_price = self.request.query_params.get("max_price")
        if max_price:
            try:
                queryset = queryset.filter(
                    price__lte=Decimal(max_price)
                )
            except InvalidOperation:
                raise ValidationError({
                    "max_price": "Enter a valid decimal number.",
                })

        return queryset.distinct()

    def perform_create(self, serializer):
        serializer.save(organizer=self.request.user)

    @action(detail=False, methods=["get"])
    def under_budget(self, request):
        events = Event.objects.under_50_or_web_dev()
        serializer = self.get_serializer(events, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def over_capacity(self, request):
        events = Event.objects.exceeding_capacity()
        serializer = self.get_serializer(events, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["post"])
    def register(self, request, pk=None):
        event = self.get_object()

        if not request.user.is_authenticated:
            return Response(
                {"detail": "Authentication is required."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        event.attendees.add(request.user)

        return Response(
            {"detail": "Successfully registered."},
            status=status.HTTP_200_OK,
        )