
from django.core.exceptions import ValidationError
from django.db import transaction

from apps.properties.models import Room
from .models import Booking


def is_room_available(room, check_in, check_out):
    """Check whether a room has conflicting bookings."""

    conflicting_bookings = Booking.objects.filter(
        room=room,
        check_in__lt=check_out,
        check_out__gt=check_in,
        status__in=[
            Booking.BookingStatus.PENDING,
            Booking.BookingStatus.CONFIRMED,
            Booking.BookingStatus.CHECKED_IN,
        ],
    )

    return not conflicting_bookings.exists()


@transaction.atomic
def create_booking(customer, room_id, check_in, check_out, number_of_guests):
    """
    Create a booking safely while locking the selected room.
    """

    # 1. Lock the room until this transaction finishes.
    try:
        room = Room.objects.select_for_update().get(pk=room_id)
    except Room.DoesNotExist:
        raise ValidationError("The selected room does not exist.")

    # 2. Check whether the room is operational.
    if room.status != Room.RoomStatus.AVAILABLE:
        raise ValidationError("This room is not currently bookable.")

    # 3. Check the room's capacity.
    if number_of_guests < 1:
        raise ValidationError("At least one guest is required.")

    if number_of_guests > room.room_type.capacity:
        raise ValidationError("Guest count exceeds room capacity.")

    # 4. Check the requested dates.
    if check_in >= check_out:
        raise ValidationError("Check-out must be after check-in.")

    # 5. Check existing reservations.
    if not is_room_available(room, check_in, check_out):
        raise ValidationError(
            "This room is already booked for the selected dates."
        )

    # 6. Calculate the booking price.
    number_of_nights = (check_out - check_in).days

    total_price = (
        room.room_type.price_per_night * number_of_nights
    )

    # 7. Validate and save the booking.
    booking = Booking(
        customer=customer,
        room=room,
        check_in=check_in,
        check_out=check_out,
        number_of_guests=number_of_guests,
        total_price=total_price,
        status=Booking.BookingStatus.PENDING,
    )

    booking.full_clean()
    booking.save()

    return booking



@transaction.atomic
def confirm_booking(booking_id, owner):

    # Lock the booking first.
    try:
        booking = (
            Booking.objects
            .select_for_update()
            .get(pk=booking_id)
        )
    except Booking.DoesNotExist:
        raise ValidationError("Booking does not exist.")

    # Lock the room before checking availability.
    room = Room.objects.select_for_update().get(
        pk=booking.room_id
    )

    # Verify property ownership.
    if room.room_type.property.owner_id != owner.id:
        raise ValidationError(
            "You cannot manage another owner's booking."
        )

    # Only pending bookings can be confirmed.
    if booking.status != Booking.BookingStatus.PENDING:
        raise ValidationError(
            "Only pending bookings can be confirmed."
        )

    # Recheck availability, excluding this booking itself.
    conflicting_bookings = Booking.objects.filter(
        room=room,
        check_in__lt=booking.check_out,
        check_out__gt=booking.check_in,
        status__in=[
            Booking.BookingStatus.PENDING,
            Booking.BookingStatus.CONFIRMED,
            Booking.BookingStatus.CHECKED_IN,
        ],
    ).exclude(pk=booking.pk)

    if conflicting_bookings.exists():
        raise ValidationError(
            "This room has another booking for these dates."
        )

    booking.status = Booking.BookingStatus.CONFIRMED
    booking.save(update_fields=["status", "updated_at"])

    return booking

    booking = (
        Booking.objects
        .select_for_update()
        .select_related("room__room_type__property")
        .get(pk=booking_id)
    )

    if booking.room.room_type.property.owner_id != owner.id:
        raise ValidationError(
            "You cannot manage bookings for another owner's property."
        )

    if booking.status != Booking.BookingStatus.PENDING:
        raise ValidationError(
            "Only pending bookings can be confirmed."
        )

    booking.status = Booking.BookingStatus.CONFIRMED
    booking.save(update_fields=["status", "updated_at"])

    return booking


@transaction.atomic
def reject_booking(booking_id, owner):
    booking = (
        Booking.objects
        .select_for_update()
        .select_related("room__room_type__property")
        .get(pk=booking_id)
    )

    if booking.room.room_type.property.owner_id != owner.id:
        raise ValidationError(
            "You cannot manage bookings for another owner's property."
        )

    if booking.status != Booking.BookingStatus.PENDING:
        raise ValidationError(
            "Only pending bookings can be rejected."
        )

    booking.status = Booking.BookingStatus.REJECTED
    booking.save(update_fields=["status", "updated_at"])

    return booking

