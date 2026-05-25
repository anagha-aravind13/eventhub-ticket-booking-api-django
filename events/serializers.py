from rest_framework import serializers
from .models import Event


class EventSerializer(serializers.ModelSerializer):
    created_by = serializers.ReadOnlyField(source='created_by.username')

    class Meta:
        model = Event
        fields = [
            'id',
            'title',
            'description',
            'venue',
            'total_seats',
            'available_seats',
            'event_date',
            'created_by',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['available_seats', 'created_by', 'created_at', 'updated_at']

    def validate(self, data):
        total_seats = data.get('total_seats', getattr(self.instance, 'total_seats', None))
        if total_seats is not None and total_seats < 1:
            raise serializers.ValidationError({'total_seats': 'Total seats must be at least 1.'})

        if self.instance is not None:
            booked = self.instance.total_seats - self.instance.available_seats
            if total_seats is not None and total_seats < booked:
                raise serializers.ValidationError(
                    {'total_seats': 'Total seats cannot be lower than already booked seats.'}
                )

        return data

    def create(self, validated_data):
        validated_data['available_seats'] = validated_data['total_seats']
        return super().create(validated_data)
