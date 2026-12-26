from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, NotificationSetting

class NotificationSettingInline(admin.StackedInline):
    model = NotificationSetting
    can_delete = False
    verbose_name_plural = 'تنظیمات اعلان‌ها'

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    inlines = (NotificationSettingInline,)
    list_display = ('username', 'email', 'first_name', 'language', 'calendar_system', 'theme', 'currency_symbol', 'is_staff')
    list_filter = ('language', 'calendar_system', 'theme', 'is_staff', 'is_superuser', 'is_active')
    search_fields = ('username', 'first_name', 'email')
    ordering = ('username',)

    fieldsets = BaseUserAdmin.fieldsets + (
        ('تنظیمات اختصاصی Pulse', {
            'fields': ('language', 'calendar_system', 'theme', 'currency_symbol')
        }),
    )

@admin.register(NotificationSetting)
class NotificationSettingAdmin(admin.ModelAdmin):
    list_display = ('user', 'master_enabled', 'task_reminders_enabled', 'daily_digest_enabled', 'daily_digest_time', 'channel')
    list_filter = ('master_enabled', 'task_reminders_enabled', 'daily_digest_enabled', 'channel')
    search_fields = ('user__username', 'user__email')
