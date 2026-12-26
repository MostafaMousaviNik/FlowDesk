from django.contrib import admin
from .models import PushSubscription, NotificationLog

@admin.register(PushSubscription)
class PushSubscriptionAdmin(admin.ModelAdmin):
    list_display = ('user', 'device_label', 'endpoint_truncated', 'created_at', 'last_used_at')
    list_filter = ('user',)
    search_fields = ('user__username', 'device_label', 'endpoint')

    def endpoint_truncated(self, obj):
        return (obj.endpoint[:45] + '...') if len(obj.endpoint) > 45 else obj.endpoint
    endpoint_truncated.short_description = 'Endpoint URL'

@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'type', 'status', 'sent_at')
    list_filter = ('type', 'status', 'user')
    search_fields = ('title', 'body', 'user__username')
    date_hierarchy = 'sent_at'
