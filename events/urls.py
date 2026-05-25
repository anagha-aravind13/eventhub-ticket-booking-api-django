from django.urls import path
from .views import event_list, event_detail, my_events

urlpatterns = [
    path('', event_list, name='event-list'),
    path('my-events/', my_events, name='my-events'),
    path('<int:event_id>/', event_detail, name='event-detail'),
]
