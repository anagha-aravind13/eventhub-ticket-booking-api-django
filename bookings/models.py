from django.contrib.auth.models import User
from django.db import models


def booking_status_choices():
    return [
        ('CONFIRMED', 'Confirmed'),
        ('CANCELLED', 'Cancelled'),
    ]


class Booking(models.Model):
    STATUS_CONFIRMED = 'CONFIRMED'
    STATUS_CANCELLED = 'CANCELLED'

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    event = models.ForeignKey('events.Event', on_delete=models.CASCADE, related_name='bookings')
    tickets_booked = models.PositiveIntegerField()
    booking_status = models.CharField(
        max_length=10,
        choices=booking_status_choices(),
        default=STATUS_CONFIRMED,
    )
    booking_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-booking_date']

    def __str__(self):
        return f"Booking {self.pk} by {self.user.username} for {self.event.title}"
