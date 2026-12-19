from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.db.models import Count, F, Q
from django.utils.text import slugify


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("An email address is required.")

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    username = None
    email = models.EmailField(unique=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.email


class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class EventManager(models.Manager):
    def active_with_details(self):
        return (
            self.get_queryset()
            .filter(is_active=True)
            .select_related("category", "organizer")
            .prefetch_related("attendees")
        )

    def under_50_or_web_dev(self):
        return (
            self.get_queryset()
            .filter(
                Q(price__lt=50.00)
                | Q(category__slug="web-dev")
            )
            .select_related("category", "organizer")
        )

    def exceeding_capacity(self):
        return (
            self.get_queryset()
            .annotate(registered_count=Count("attendees"))
            .filter(registered_count__gt=F("max_capacity"))
            .select_related("category", "organizer")
        )


class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="events",
    )
    organizer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="organized_events",
    )
    attendees = models.ManyToManyField(
        User,
        related_name="registered_events",
        blank=True,
    )
    price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0,
    )
    max_capacity = models.PositiveIntegerField(default=100)
    is_active = models.BooleanField(default=True)
    location = models.CharField(max_length=255, blank=True)
    start_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = EventManager()

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title