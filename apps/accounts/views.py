
from django.contrib import messages
from django.contrib.auth import login
from django.shortcuts import render, redirect

from .forms import CustomerRegistrationForm


def register_view(request):

    # Redirect already authenticated users.
    if request.user.is_authenticated:
        return redirect("booking_create")

    if request.method == "POST":
        form = CustomerRegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()

            # Automatically log in the newly registered customer.
            login(request, user)

            messages.success(
                request,
                "Your account has been created successfully!",
            )

            return redirect("booking_create")

    else:
        form = CustomerRegistrationForm()

    return render(
        request,
        "accounts/register.html",
        {"form": form},
    )

