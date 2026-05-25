from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from bookings.models import Booking
from bookings.serializers import BookingSerializer, CreateBookingSerializer
from events.models import Event


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_booking(request):
    serializer = CreateBookingSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    event_id = serializer.validated_data['event_id']
    tickets_booked = serializer.validated_data['tickets_booked']

    with transaction.atomic():
        event = get_object_or_404(Event.objects.select_for_update(), pk=event_id)
        if tickets_booked > event.available_seats:
            return Response(
                {'detail': 'Not enough seats available.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        event.available_seats -= tickets_booked
        event.save()

        booking = Booking.objects.create(
            user=request.user,
            event=event,
            tickets_booked=tickets_booked,
        )

    response_serializer = BookingSerializer(booking)
    return Response(response_serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def booking_history(request):
    bookings = Booking.objects.filter(user=request.user).select_related('event')
    serializer = BookingSerializer(bookings, many=True)
    return Response(serializer.data)


@api_view(['PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def booking_detail(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id)
    if booking.user != request.user:
        return Response({'detail': 'You may only modify your own bookings.'}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'DELETE':
        if booking.booking_status == Booking.STATUS_CANCELLED:
            return Response({'detail': 'Booking is already cancelled.'}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            event = get_object_or_404(Event.objects.select_for_update(), pk=booking.event_id)
            event.available_seats = min(event.total_seats, event.available_seats + booking.tickets_booked)
            event.save()

            booking.booking_status = Booking.STATUS_CANCELLED
            booking.save()

        return Response(status=status.HTTP_204_NO_CONTENT)

    if request.method == 'PATCH':
        new_status = request.data.get('booking_status')
        if new_status not in {Booking.STATUS_CONFIRMED, Booking.STATUS_CANCELLED}:
            return Response(
                {'detail': 'booking_status must be CONFIRMED or CANCELLED.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if new_status == Booking.STATUS_CANCELLED:
            if booking.booking_status == Booking.STATUS_CANCELLED:
                return Response({'detail': 'Booking is already cancelled.'}, status=status.HTTP_400_BAD_REQUEST)

            with transaction.atomic():
                event = get_object_or_404(Event.objects.select_for_update(), pk=booking.event_id)
                event.available_seats = min(event.total_seats, event.available_seats + booking.tickets_booked)
                event.save()
                booking.booking_status = Booking.STATUS_CANCELLED
                booking.save()

            serializer = BookingSerializer(booking)
            return Response(serializer.data)

        if new_status == Booking.STATUS_CONFIRMED:
            if booking.booking_status == Booking.STATUS_CONFIRMED:
                return Response({'detail': 'Booking is already confirmed.'}, status=status.HTTP_400_BAD_REQUEST)
            return Response(
                {'detail': 'Reconfirmation of cancelled bookings is not supported.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

    return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)
