from django.contrib import admin

from .models import Event


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'venue', 'event_date', 'total_seats', 'available_seats', 'created_by')
    list_filter = ('event_date', 'venue')
    search_fields = ('title', 'venue', 'description')
