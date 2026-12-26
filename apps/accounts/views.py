from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from .forms import SignUpForm, UserPreferencesForm, NotificationSettingForm
from .models import NotificationSetting

def auto_seed_user_defaults(user):
    from apps.tasks.models import TaskCategory
    from apps.finance.models import FinanceCategory, PaymentAccount

    # Task Categories
    if not TaskCategory.objects.filter(user=user).exists():
        TaskCategory.objects.bulk_create([
            TaskCategory(user=user, name='کاری و پروژه‌ها', color='#6366f1', icon='briefcase'),
            TaskCategory(user=user, name='شخصی', color='#10b981', icon='user'),
            TaskCategory(user=user, name='سلامت و ورزش', color='#ec4899', icon='heart'),
            TaskCategory(user=user, name='مالی و قبوض', color='#f59e0b', icon='dollar-sign'),
            TaskCategory(user=user, name='آموزش و مطالعه', color='#8b5cf6', icon='book'),
        ])

    # Finance Categories
    if not FinanceCategory.objects.filter(user=user).exists():
        FinanceCategory.objects.bulk_create([
            FinanceCategory(user=user, name='خوراک و روزمره', type='expense', color='#f97316', icon='shopping-cart'),
            FinanceCategory(user=user, name='مسکن و اجاره', type='expense', color='#06b6d4', icon='home'),
            FinanceCategory(user=user, name='حمل و نقل', type='expense', color='#3b82f6', icon='car'),
            FinanceCategory(user=user, name='حقوق و درآمد', type='income', color='#10b981', icon='arrow-down-circle'),
            FinanceCategory(user=user, name='پروژه و فریلنس', type='income', color='#8b5cf6', icon='zap'),
            FinanceCategory(user=user, name='اشتراک‌ها', type='expense', color='#ec4899', icon='credit-card'),
        ])

    # Payment Accounts
    if not PaymentAccount.objects.filter(user=user).exists():
        PaymentAccount.objects.create(
            user=user,
            name='حساب جاری اصلی',
            type='bank',
            is_default=True
        )

def register_view(request):
    if request.user.is_authenticated:
        return redirect('tasks:dashboard')

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            auto_seed_user_defaults(user)
            login(request, user)
            messages.success(request, 'خوش آمدید! حساب کاربری شما با موفقیت ایجاد شد.')
            return redirect('tasks:dashboard')
    else:
        form = SignUpForm()
    return render(request, 'accounts/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('tasks:dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            auto_seed_user_defaults(user)
            return redirect('tasks:dashboard')
        else:
            messages.error(request, 'نام کاربری یا کلمه عبور نادرست است.')
    return render(request, 'accounts/login.html')

def logout_view(request):
    logout(request)
    return redirect('accounts:login')

@login_required
def settings_view(request):
    user = request.user
    notification_setting, _ = NotificationSetting.objects.get_or_create(user=user)

    if request.method == 'POST':
        pref_form = UserPreferencesForm(request.POST, instance=user)
        notif_form = NotificationSettingForm(request.POST, instance=notification_setting)

        if 'update_preferences' in request.POST and pref_form.is_valid():
            pref_form.save()
            messages.success(request, 'تنظیمات ظاهری با موفقیت ذخیره شد.')
            return redirect('accounts:settings')

        if 'update_notifications' in request.POST and notif_form.is_valid():
            notif_form.save()
            messages.success(request, 'تنظیمات یادآوری و پوش نوتیفیکیشن ذخیره شد.')
            return redirect('accounts:settings')
    else:
        pref_form = UserPreferencesForm(instance=user)
        notif_form = NotificationSettingForm(instance=notification_setting)

    return render(request, 'settings/preferences.html', {
        'pref_form': pref_form,
        'notif_form': notif_form,
    })
