
from .models import Booking


def is_room_available(room, check_in, check_out):
    """
    Return True if the room has no conflicting bookings
    during the requested date range.
    """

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
