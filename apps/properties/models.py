
from django.conf import settings
from django.db import models


class Property(models.Model):

    class PropertyType(models.TextChoices):
        HOTEL = "HOTEL", "Hotel"
        HOMESTAY = "HOMESTAY", "Homestay"
        RESORT = "RESORT", "Resort"
        GUESTHOUSE = "GUESTHOUSE", "Guesthouse"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="properties",
        limit_choices_to={"role": "OWNER"},
    )

    name = models.CharField(max_length=200)

    property_type = models.CharField(
        max_length=20,
        choices=PropertyType.choices,
    )

    description = models.TextField(blank=True)
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=100, default="Pokhara")
    phone_number = models.CharField(max_length=15)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class RoomType(models.Model):

    property = models.ForeignKey(
        Property,
        on_delete=models.CASCADE,
        related_name="room_types",
    )

    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    price_per_night = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    capacity = models.PositiveSmallIntegerField(default=2)
    total_rooms = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} - {self.property.name}"


class Room(models.Model):

    class RoomStatus(models.TextChoices):
        AVAILABLE = "AVAILABLE", "Available"
        MAINTENANCE = "MAINTENANCE", "Maintenance"
        INACTIVE = "INACTIVE", "Inactive"

    room_type = models.ForeignKey(
        RoomType,
        on_delete=models.CASCADE,
        related_name="rooms",
    )

    room_number = models.CharField(max_length=20)
    floor = models.PositiveSmallIntegerField(default=1)

    status = models.CharField(
        max_length=20,
        choices=RoomStatus.choices,
        default=RoomStatus.AVAILABLE,
    )

    def __str__(self):
        return f"Room {self.room_number} - {self.room_type.name}"

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["room_type", "room_number"],
                name="unique_room_number_per_room_type",
            )
        ]
