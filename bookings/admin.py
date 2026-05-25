from django.contrib import admin

from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'event', 'tickets_booked', 'booking_status', 'booking_date')
    list_filter = ('booking_status', 'booking_date')
    search_fields = ('user__username', 'event__title')
