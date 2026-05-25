from django.urls import path
from .views import create_booking, booking_detail, booking_history

urlpatterns = [
    path('', create_booking, name='create-booking'),
    path('<int:booking_id>/', booking_detail, name='booking-detail'),
    path('history/', booking_history, name='booking-history'),
]
