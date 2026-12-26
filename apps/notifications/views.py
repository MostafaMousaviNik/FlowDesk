import json
from django.http import JsonResponse, HttpResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.shortcuts import get_object_or_404, render
from .models import PushSubscription, NotificationLog
from apps.finance.models import Reminder

def get_vapid_key_view(request):
    return JsonResponse({'publicKey': getattr(settings, 'VAPID_PUBLIC_KEY', '')})

@login_required
@csrf_exempt
def subscribe_push_view(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            endpoint = data.get('endpoint')
            keys = data.get('keys', {})
            device_label = data.get('deviceLabel')
            user_agent = request.META.get('HTTP_USER_AGENT', '')

            PushSubscription.objects.update_or_create(
                endpoint=endpoint,
                defaults={
                    'user': request.user,
                    'keys_p256dh': keys.get('p256dh', ''),
                    'keys_auth': keys.get('auth', ''),
                    'device_label': device_label,
                    'user_agent': user_agent,
                }
            )
            return JsonResponse({'status': 'subscribed'})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    return JsonResponse({'error': 'Invalid method'}, status=405)

@login_required
@csrf_exempt
def snooze_reminder_view(request, reminder_id):
    reminder = get_object_or_404(Reminder, id=reminder_id)
    minutes = int(request.POST.get('minutes', 10))
    from django.utils import timezone
    import datetime

    new_time = timezone.now() + datetime.timedelta(minutes=minutes)
    reminder.remind_at = new_time
    reminder.status = 'snoozed'
    reminder.snoozed_until = new_time
    reminder.save()

    return JsonResponse({'status': 'snoozed', 'new_time': new_time.isoformat()})

@login_required
def notification_logs_view(request):
    logs = NotificationLog.objects.filter(user=request.user)[:30]
    return render(request, 'components/notification_dropdown.html', {'logs': logs})
