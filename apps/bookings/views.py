
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import render, redirect
from django.contrib.auth import get_user_model

from .forms import BookingForm
from .services import create_booking


User = get_user_model()


@login_required
def create_booking_view(request):

    # Only customers can create bookings.
    if request.user.role != User.Role.CUSTOMER:
        messages.error(
            request,
            "Only customers can create bookings.",
        )
        return redirect("home")

    if request.method == "POST":
        form = BookingForm(request.POST)

        if form.is_valid():
            try:
                booking = create_booking(
                    customer=request.user,
                    room_id=form.cleaned_data["room"].id,
                    check_in=form.cleaned_data["check_in"],
                    check_out=form.cleaned_data["check_out"],
                    number_of_guests=form.cleaned_data[
                        "number_of_guests"
                    ],
                )

                return render(
                    request,
                    "bookings/booking_success.html",
                    {"booking": booking},
                )

            except ValidationError as error:
                form.add_error(None, error)

    else:
        form = BookingForm()

    return render(
        request,
        "bookings/create_booking.html",
        {"form": form},
    )
