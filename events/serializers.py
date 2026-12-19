from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Category, Event

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "first_name", "last_name"]


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug"]


class EventSerializer(serializers.ModelSerializer):
    category_detail = CategorySerializer(
        source="category",
        read_only=True,
    )
    organizer_detail = UserSerializer(
        source="organizer",
        read_only=True,
    )
    attendee_count = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            "id",
            "title",
            "description",
            "category",
            "category_detail",
            "organizer",
            "organizer_detail",
            "attendees",
            "attendee_count",
            "price",
            "max_capacity",
            "is_active",
            "location",
            "start_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "organizer",
            "attendee_count",
            "created_at",
            "updated_at",
        ]

    def get_attendee_count(self, obj):
        if hasattr(obj, "registered_count"):
            return obj.registered_count
        return obj.attendees.count()

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Price cannot be negative.")
        return value

    def validate_max_capacity(self, value):
        if value < 1:
            raise serializers.ValidationError(
                "Maximum capacity must be at least 1."
            )
        return value