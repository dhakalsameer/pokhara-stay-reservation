
from django import forms
from django.utils import timezone

from apps.properties.models import Room


class BookingForm(forms.Form):

    room = forms.ModelChoiceField(
        queryset=Room.objects.none(),
        empty_label="Select a room",
        widget=forms.Select(attrs={
            "class": "form-select",
        }),
    )

    check_in = forms.DateField(
        widget=forms.DateInput(attrs={
            "type": "date",
            "class": "form-control",
        }),
    )

    check_out = forms.DateField(
        widget=forms.DateInput(attrs={
            "type": "date",
            "class": "form-control",
        }),
    )

    number_of_guests = forms.IntegerField(
        min_value=1,
        widget=forms.NumberInput(attrs={
            "class": "form-control",
            "min": "1",
        }),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["room"].queryset = Room.objects.filter(
            status=Room.RoomStatus.AVAILABLE,
            room_type__is_active=True,
            room_type__property__is_active=True,
        ).select_related(
            "room_type",
            "room_type__property",
        )

    def clean(self):
        cleaned_data = super().clean()

        check_in = cleaned_data.get("check_in")
        check_out = cleaned_data.get("check_out")
        room = cleaned_data.get("room")
        guests = cleaned_data.get("number_of_guests")

        if check_in and check_in < timezone.localdate():
            self.add_error(
                "check_in",
                "Check-in cannot be in the past.",
            )

        if check_in and check_out:
            if check_in >= check_out:
                self.add_error(
                    "check_out",
                    "Check-out must be after check-in.",
                )

        if room and guests:
            if guests > room.room_type.capacity:
                self.add_error(
                    "number_of_guests",
                    "Guest count exceeds room capacity.",
                )

        return cleaned_data
