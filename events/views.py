from datetime import datetime

from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from bookings.models import Booking
from .models import Event
from .serializers import EventSerializer


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def event_list(request):
    if request.method == 'GET':
        queryset = Event.objects.all()
        title = request.query_params.get('title')
        venue = request.query_params.get('venue')
        event_date = request.query_params.get('date')

        if title:
            queryset = queryset.filter(title__icontains=title)
        if venue:
            queryset = queryset.filter(venue__icontains=venue)
        if event_date:
            try:
                parsed_date = datetime.fromisoformat(event_date).date()
                queryset = queryset.filter(event_date__date=parsed_date)
            except ValueError:
                return Response(
                    {'detail': 'Invalid date format. Use YYYY-MM-DD.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        paginator = PageNumberPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = EventSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    if not request.user.is_staff:
        return Response({'detail': 'Admin permissions required.'}, status=status.HTTP_403_FORBIDDEN)

    serializer = EventSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(created_by=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_events(request):
    events = Event.objects.filter(
        bookings__user=request.user,
        bookings__booking_status=Booking.STATUS_CONFIRMED,
    ).distinct()

    paginator = PageNumberPagination()
    page = paginator.paginate_queryset(events, request)
    serializer = EventSerializer(page, many=True)
    return paginator.get_paginated_response(serializer.data)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def event_detail(request, event_id):
    event = get_object_or_404(Event, pk=event_id)

    if request.method == 'GET':
        serializer = EventSerializer(event)
        return Response(serializer.data)

    if not request.user.is_staff:
        return Response({'detail': 'Admin permissions required.'}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'PUT':
        serializer = EventSerializer(event, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == 'DELETE':
        event.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
