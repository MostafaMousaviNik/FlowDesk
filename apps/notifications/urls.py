from django.urls import path
from . import views

app_name = 'notifications'

urlpatterns = [
    path('vapid-key/', views.get_vapid_key_view, name='vapid_key'),
    path('subscribe/', views.subscribe_push_view, name='subscribe'),
    path('reminders/<uuid:reminder_id>/snooze/', views.snooze_reminder_view, name='snooze'),
    path('logs/', views.notification_logs_view, name='logs'),
]
