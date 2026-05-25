from rest_framework import serializers
from .models import Booking
from events.models import Event


class BookingSerializer(serializers.ModelSerializer):
    event_title = serializers.ReadOnlyField(source='event.title')
    event_date = serializers.ReadOnlyField(source='event.event_date')
    user = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = Booking
        fields = [
            'id',
            'user',
            'event',
            'event_title',
            'event_date',
            'tickets_booked',
            'booking_status',
            'booking_date',
        ]
        read_only_fields = ['id', 'user', 'event_title', 'event_date', 'booking_status', 'booking_date']


class CreateBookingSerializer(serializers.Serializer):
    event_id = serializers.IntegerField()
    tickets_booked = serializers.IntegerField(min_value=1)

    def validate_event_id(self, value):
        try:
            Event.objects.get(pk=value)
        except Event.DoesNotExist:
            raise serializers.ValidationError('Event does not exist.')
        return value

    def validate_tickets_booked(self, value):
        if value < 1:
            raise serializers.ValidationError('You must book at least one ticket.')
        return value

    def validate(self, data):
        event = Event.objects.get(pk=data['event_id'])
        if data['tickets_booked'] > event.available_seats:
            raise serializers.ValidationError({'tickets_booked': 'Not enough seats available.'})
        return data
