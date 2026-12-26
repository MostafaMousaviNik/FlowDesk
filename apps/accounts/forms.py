from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import NotificationSetting

User = get_user_model()

class SignUpForm(UserCreationForm):
    display_name = forms.CharField(max_length=150, required=True, label="نام نمایشی")
    email = forms.EmailField(required=True, label="ایمیل")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'display_name', 'language', 'calendar_system', 'theme', 'currency_symbol')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data.get('display_name', '')
        if commit:
            user.save()
            NotificationSetting.objects.create(user=user)
        return user

class UserPreferencesForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'language', 'calendar_system', 'theme', 'currency_symbol']
        labels = {
            'first_name': 'نام و نام خانوادگی',
            'language': 'زبان رابط کاربری',
            'calendar_system': 'سیستم تقویم',
            'theme': 'پوسته ظاهری',
            'currency_symbol': 'نماد واحد پول',
        }

class NotificationSettingForm(forms.ModelForm):
    class Meta:
        model = NotificationSetting
        fields = [
            'master_enabled',
            'task_reminders_enabled',
            'finance_due_enabled',
            'daily_digest_enabled',
            'daily_digest_time',
            'overdue_alert_enabled',
            'spending_alert_enabled',
            'quiet_hours_start',
            'quiet_hours_end',
            'min_priority_for_reminder',
            'sound_enabled',
        ]
