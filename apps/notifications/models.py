import uuid
from django.db import models
from django.conf import settings

class PushSubscription(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='push_subscriptions')
    endpoint = models.TextField(unique=True)
    keys_p256dh = models.CharField(max_length=255)
    keys_auth = models.CharField(max_length=255)
    device_label = models.CharField(max_length=150, null=True, blank=True)
    user_agent = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_used_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Subscription {self.device_label or 'Device'} for {self.user.username}"

class NotificationLog(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notification_logs')
    type = models.CharField(max_length=50) # 'task_reminder' | 'daily_digest' | 'overdue' | 'finance_alert'
    title = models.CharField(max_length=255)
    body = models.TextField()
    related_task_id = models.UUIDField(null=True, blank=True)
    related_transaction_id = models.UUIDField(null=True, blank=True)
    status = models.CharField(max_length=20, default="sent") # 'sent' | 'failed' | 'clicked' | 'dismissed'
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-sent_at']

    def __str__(self):
        return f"[{self.type}] {self.title} -> {self.user.username}"
