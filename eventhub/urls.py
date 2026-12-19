from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView
from rest_framework.routers import DefaultRouter

from events.views import CategoryViewSet, EventViewSet

router = DefaultRouter()
router.register("categories", CategoryViewSet, basename="category")
router.register("events", EventViewSet, basename="event")

urlpatterns = [
    path("", RedirectView.as_view(url="/api/events/", permanent=False)),
    path("admin/", admin.site.urls),
    path("api/", include(router.urls)),
]