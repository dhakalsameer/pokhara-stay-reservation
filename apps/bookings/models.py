
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Booking(models.Model):

    class BookingStatus(models.TextChoices):
        PENDING = "PENDING", "Pending"
        CONFIRMED = "CONFIRMED", "Confirmed"
        CANCELLED = "CANCELLED", "Cancelled"
        REJECTED = "REJECTED", "Rejected"
        CHECKED_IN = "CHECKED_IN", "Checked In"
        CHECKED_OUT = "CHECKED_OUT", "Checked Out"

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="bookings",
        limit_choices_to={"role": "CUSTOMER"},
    )

    room = models.ForeignKey(
        "properties.Room",
        on_delete=models.PROTECT,
        related_name="bookings",
    )

    check_in = models.DateField()
    check_out = models.DateField()

    number_of_guests = models.PositiveSmallIntegerField()

    total_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    status = models.CharField(
        max_length=20,
        choices=BookingStatus.choices,
        default=BookingStatus.PENDING,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        super().clean()

        if self.check_in and self.check_out:
            if self.check_in >= self.check_out:
                raise ValidationError({
                    "check_out": "Check-out must be after check-in."
                })

            if self.check_in < timezone.localdate():
                raise ValidationError({
                    "check_in": "Check-in cannot be in the past."
                })

        if self.number_of_guests and self.room_id:
            if self.number_of_guests > self.room.room_type.capacity:
                raise ValidationError({
                    "number_of_guests": "Guest count exceeds room capacity."
                })

        if self.total_price is not None and self.total_price <= 0:
            raise ValidationError({
                "total_price": "Total price must be greater than zero."
            })

    def __str__(self):
        return (
            f"Booking #{self.pk} - "
            f"{self.customer.username} - "
            f"Room {self.room.room_number}"
        )

    class Meta:
        ordering = ["-created_at"]
