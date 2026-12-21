
from django.contrib import admin
from .models import Property, RoomType, Room


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "property_type",
        "owner",
        "city",
        "is_active",
        "created_at",
    )

    list_filter = ("property_type", "city", "is_active")
    search_fields = ("name", "address", "owner__username")
    list_per_page = 20


@admin.register(RoomType)
class RoomTypeAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "property",
        "price_per_night",
        "capacity",
        "total_rooms",
        "is_active",
    )

    list_filter = ("is_active",)
    search_fields = ("name", "property__name")


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = (
        "room_number",
        "room_type",
        "floor",
        "status",
    )

    list_filter = ("status", "floor")
    search_fields = ("room_number", "room_type__name")
