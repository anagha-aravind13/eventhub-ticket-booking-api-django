from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models


class Event(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    venue = models.CharField(max_length=255)
    total_seats = models.PositiveIntegerField()
    available_seats = models.PositiveIntegerField(default=0)
    event_date = models.DateTimeField()
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='events')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['event_date']

    def clean(self):
        if self.total_seats < 1:
            raise ValidationError('Total seats must be at least 1.')
        if self.available_seats < 0:
            raise ValidationError('Available seats cannot be negative.')
        if self.available_seats > self.total_seats:
            raise ValidationError('Available seats cannot exceed total seats.')

    def save(self, *args, **kwargs):
        if self.pk is None:
            self.available_seats = self.total_seats
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} @ {self.venue} ({self.event_date.isoformat()})"
