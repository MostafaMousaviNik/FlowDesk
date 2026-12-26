from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    class Language(models.TextChoices):
        FA = 'fa', 'Persian (فارسی)'
        EN = 'en', 'English'

    class CalendarSystem(models.TextChoices):
        JALALI = 'jalali', 'Jalali (هجری شمسی)'
        GREGORIAN = 'gregorian', 'Gregorian (میلادی)'

    class Theme(models.TextChoices):
        LIGHT = 'light', 'Light'
        DARK = 'dark', 'Dark'
        SYSTEM = 'system', 'System'

    language = models.CharField(max_length=2, choices=Language.choices, default=Language.FA)
    calendar_system = models.CharField(max_length=10, choices=CalendarSystem.choices, default=CalendarSystem.JALALI)
    theme = models.CharField(max_length=10, choices=Theme.choices, default=Theme.DARK)
    currency_symbol = models.CharField(max_length=20, default='تومان')

    def __str__(self):
        return self.get_full_name() or self.username

class NotificationSetting(models.Model):
    class Priority(models.TextChoices):
        LOW = 'low', 'Low'
        MEDIUM = 'medium', 'Medium'
        HIGH = 'high', 'High'
        URGENT = 'urgent', 'Urgent'

    class PushChannel(models.TextChoices):
        PUSH = 'push', 'Web Push'
        IN_APP = 'in_app', 'In App'
        BOTH = 'both', 'Both'

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='notification_setting')
    master_enabled = models.BooleanField(default=True)
    task_reminders_enabled = models.BooleanField(default=True)
    finance_due_enabled = models.BooleanField(default=True)
    daily_digest_enabled = models.BooleanField(default=True)
    daily_digest_time = models.CharField(max_length=5, default='08:00')
    overdue_alert_enabled = models.BooleanField(default=True)
    spending_alert_enabled = models.BooleanField(default=True)
    quiet_hours_start = models.CharField(max_length=5, null=True, blank=True, default='23:00')
    quiet_hours_end = models.CharField(max_length=5, null=True, blank=True, default='07:00')
    min_priority_for_reminder = models.CharField(max_length=10, choices=Priority.choices, default=Priority.MEDIUM)
    channel = models.CharField(max_length=10, choices=PushChannel.choices, default=PushChannel.BOTH)
    sound_enabled = models.BooleanField(default=True)

    def __str__(self):
        return f"NotificationSetting for {self.user.username}"
