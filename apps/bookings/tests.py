
from datetime import date
from django.core.exceptions import ValidationError
from apps.bookings.services import create_booking
from apps.bookings.services import confirm_booking, reject_booking
from apps.bookings.forms import BookingForm

from django.test import TestCase

from apps.accounts.models import User
from apps.properties.models import Property, RoomType, Room
from apps.bookings.models import Booking
from apps.bookings.services import is_room_available


class RoomAvailabilityTests(TestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username="hotel_owner",
            password="testpassword123",
            role=User.Role.OWNER,
        )

        self.customer = User.objects.create_user(
            username="customer1",
            password="testpassword123",
            role=User.Role.CUSTOMER,
        )

        self.property = Property.objects.create(
            owner=self.owner,
            name="Pokhara Mountain View Hotel",
            property_type=Property.PropertyType.HOTEL,
            address="Lakeside, Pokhara",
            phone_number="9800000000",
        )

        self.room_type = RoomType.objects.create(
            property=self.property,
            name="Deluxe Room",
            price_per_night=3500,
            capacity=2,
            total_rooms=2,
        )

        self.room = Room.objects.create(
            room_type=self.room_type,
            room_number="201",
        )

        Booking.objects.create(
            customer=self.customer,
            room=self.room,
            check_in=date(2027, 1, 10),
            check_out=date(2027, 1, 13),
            number_of_guests=2,
            total_price=10500,
            status=Booking.BookingStatus.CONFIRMED,
        )

    def test_create_booking_successfully(self):
        booking = create_booking(
            customer=self.customer,
            room_id=self.room.id,
            check_in=date(2027, 1, 14),
            check_out=date(2027, 1, 17),
            number_of_guests=2,
        )

        self.assertEqual(
            booking.status,
            Booking.BookingStatus.PENDING,
        )

        self.assertEqual(booking.total_price, 10500)

    def test_create_booking_rejects_overlapping_dates(self):
        with self.assertRaises(ValidationError):
            create_booking(
                customer=self.customer,
                room_id=self.room.id,
                check_in=date(2027, 1, 11),
                check_out=date(2027, 1, 14),
                number_of_guests=2,
            )

    def test_overlapping_booking_is_unavailable(self):
        result = is_room_available(
            self.room,
            date(2027, 1, 11),
            date(2027, 1, 14),
        )

        self.assertFalse(result)

    def test_checkout_day_can_be_next_checkin_day(self):
        result = is_room_available(
            self.room,
            date(2027, 1, 13),
            date(2027, 1, 15),
        )

        self.assertTrue(result)

    def test_booking_after_existing_booking_is_available(self):
        result = is_room_available(
            self.room,
            date(2027, 1, 14),
            date(2027, 1, 16),
        )

        self.assertTrue(result)

    def test_cancelled_booking_does_not_block_room(self):
        Booking.objects.filter(room=self.room).update(
            status=Booking.BookingStatus.CANCELLED
        )

        result = is_room_available(
            self.room,
            date(2027, 1, 11),
            date(2027, 1, 14),
        )

        self.assertTrue(result)

    
    def test_owner_can_confirm_pending_booking(self):
        booking = Booking.objects.create(
            customer=self.customer,
            room=self.room,
            check_in=date(2027, 1, 14),
            check_out=date(2027, 1, 16),
            number_of_guests=2,
            total_price=7000,
            status=Booking.BookingStatus.PENDING,
        )

        confirmed = confirm_booking(booking.id, self.owner)

        self.assertEqual(
            confirmed.status,
            Booking.BookingStatus.CONFIRMED,
        )

    def test_owner_cannot_manage_another_owners_booking(self):
        another_owner = User.objects.create_user(
            username="another_owner",
            password="testpassword123",
            role=User.Role.OWNER,
        )

        booking = Booking.objects.create(
            customer=self.customer,
            room=self.room,
            check_in=date(2027, 1, 14),
            check_out=date(2027, 1, 16),
            number_of_guests=2,
            total_price=7000,
            status=Booking.BookingStatus.PENDING,
        )

        with self.assertRaises(ValidationError):
            confirm_booking(booking.id, another_owner)

    
    def test_confirmation_rejects_overlapping_pending_booking(self):
        first_booking = Booking.objects.create(
            customer=self.customer,
            room=self.room,
            check_in=date(2027, 1, 14),
            check_out=date(2027, 1, 17),
            number_of_guests=2,
            total_price=10500,
            status=Booking.BookingStatus.CONFIRMED,
        )

        second_booking = Booking.objects.create(
            customer=self.customer,
            room=self.room,
            check_in=date(2027, 1, 15),
            check_out=date(2027, 1, 18),
            number_of_guests=2,
            total_price=10500,
            status=Booking.BookingStatus.PENDING,
        )

        with self.assertRaises(ValidationError):
            confirm_booking(second_booking.id, self.owner)

        second_booking.refresh_from_db()

        self.assertEqual(
            second_booking.status,
            Booking.BookingStatus.PENDING,
        )

    
    def test_booking_form_accepts_valid_data(self):
        form = BookingForm(data={
            "room": self.room.id,
            "check_in": "2027-01-14",
            "check_out": "2027-01-16",
            "number_of_guests": 2,
        })

        self.assertTrue(form.is_valid(), form.errors)

    def test_booking_form_rejects_invalid_date_range(self):
        form = BookingForm(data={
            "room": self.room.id,
            "check_in": "2027-01-16",
            "check_out": "2027-01-14",
            "number_of_guests": 2,
        })

        self.assertFalse(form.is_valid())

    def test_booking_form_rejects_excess_guests(self):
        form = BookingForm(data={
            "room": self.room.id,
            "check_in": "2027-01-14",
            "check_out": "2027-01-16",
            "number_of_guests": 3,
        })

        self.assertFalse(form.is_valid())



