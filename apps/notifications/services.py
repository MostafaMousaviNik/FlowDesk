import json
from django.conf import settings
from django.utils import timezone
from pywebpush import webpush, WebPushException
from .models import PushSubscription, NotificationLog

def send_web_push(user, payload):
    """
    Sends a Web Push notification to all active devices of a user.
    """
    subscriptions = PushSubscription.objects.filter(user=user)
    if not subscriptions.exists():
        return 0

    vapid_claims = {
        "sub": getattr(settings, 'VAPID_SUBJECT', 'mailto:admin@pulse.app')
    }

    payload_data = json.dumps({
        "title": payload.get("title", "Pulse v2"),
        "body": payload.get("body", ""),
        "icon": payload.get("icon", "/static/icons/icon-192.png"),
        "badge": payload.get("badge", "/static/icons/badge-72.png"),
        "data": payload.get("data", {}),
        "actions": payload.get("actions", [
            {"action": "complete", "title": "تکمیل شد"},
            {"action": "snooze_10", "title": "۱۰ دقیقه بعد"}
        ])
    })

    sent_count = 0
    for sub in subscriptions:
        sub_info = {
            "endpoint": sub.endpoint,
            "keys": {
                "p256dh": sub.keys_p256dh,
                "auth": sub.keys_auth
            }
        }
        try:
            webpush(
                subscription_info=sub_info,
                data=payload_data,
                vapid_private_key=settings.VAPID_PRIVATE_KEY,
                vapid_claims=vapid_claims
            )
            sent_count += 1
        except WebPushException as ex:
            if ex.response and ex.response.status_code in [404, 410]:
                sub.delete()
        except Exception:
            pass

    NotificationLog.objects.create(
        user=user,
        type=payload.get("data", {}).get("type", "task_reminder"),
        title=payload.get("title", ""),
        body=payload.get("body", ""),
        related_task_id=payload.get("data", {}).get("taskId"),
        related_transaction_id=payload.get("data", {}).get("transactionId"),
        status="sent" if sent_count > 0 else "failed"
    )

    return sent_count

def evaluate_and_dispatch_reminders():
    """
    Scans for pending reminders due at or before now and dispatches Web Push.
    """
    from apps.finance.models import Reminder
    now = timezone.now()
    pending = Reminder.objects.filter(status='pending', remind_at__lte=now).select_related('task__user', 'transaction__user')

    for rem in pending:
        user = (rem.task and rem.task.user) or (rem.transaction and rem.transaction.user)
        if not user:
            continue

        setting = getattr(user, 'notification_setting', None)
        if setting and not setting.master_enabled:
            continue

        title = f"یادآوری: {rem.task.title}" if rem.task else f"یادآوری مالی: {rem.transaction.description or 'تراکنش'}"
        body = rem.task.description if rem.task and rem.task.description else "زمان انجام این برنامه فرا رسیده است."

        send_web_push(user, {
            "title": title,
            "body": body,
            "data": {
                "taskId": str(rem.task.id) if rem.task else None,
                "transactionId": str(rem.transaction.id) if rem.transaction else None,
                "type": "task_reminder"
            }
        })

        rem.status = 'sent'
        rem.save()
