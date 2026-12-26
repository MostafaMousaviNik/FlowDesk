import os
import django
import datetime

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.utils import timezone
from apps.accounts.models import NotificationSetting
from apps.accounts.views import auto_seed_user_defaults
from apps.tasks.models import Task, TaskCategory, Tag, Subtask, RecurringRule
from apps.finance.models import Transaction, FinanceCategory, PaymentAccount

User = get_user_model()

def seed_demo():
    print("Creating demo user...")
    user, created = User.objects.get_or_create(
        username='demo',
        defaults={
            'email': 'demo@pulse.app',
            'first_name': 'مهدی',
            'language': 'fa',
            'calendar_system': 'jalali',
            'theme': 'dark',
            'currency_symbol': 'تومان'
        }
    )
    user.set_password('demo1234')
    user.save()

    NotificationSetting.objects.get_or_create(user=user)
    auto_seed_user_defaults(user)

    now = timezone.now()
    today_start = now.replace(hour=9, minute=0, second=0, microsecond=0)

    work_cat = TaskCategory.objects.filter(user=user, name__contains='کاری').first()
    health_cat = TaskCategory.objects.filter(user=user, name__contains='سلامت').first()
    finance_cat = TaskCategory.objects.filter(user=user, name__contains='مالی').first()
    learn_cat = TaskCategory.objects.filter(user=user, name__contains='آموزش').first()

    # Clear existing tasks to avoid duplicates on re-seed
    Task.objects.filter(user=user).delete()
    Transaction.objects.filter(user=user).delete()

    print("Seeding demo tasks...")
    # Task 1: Urgent today
    t1 = Task.objects.create(
        user=user,
        title='بررسی و تأیید گزارش فصلی مالیات و بیمه',
        description='بررسی ردیف‌های کسورات و ارسال نسخه نهایی PDF به حسابدار شرکت.',
        priority=Task.Priority.URGENT,
        category=finance_cat,
        due_date=today_start + datetime.timedelta(hours=5),
        due_time='14:30',
        estimated_duration_minutes=45
    )
    Subtask.objects.create(task=t1, title='دانلود فایل اکسل نهایی', is_completed=True, sort_order=0)
    Subtask.objects.create(task=t1, title='انطباق با فیش‌های واریزی', is_completed=False, sort_order=1)
    Subtask.objects.create(task=t1, title='ارسال ایمیل به حسابدار', is_completed=False, sort_order=2)

    # Task 2: Completed morning run
    Task.objects.create(
        user=user,
        title='دویدن استقامتی صبحگاهی (۵ کیلومتر)',
        description='مسیر دریاچه، سرعت هدف ۵:۱۵ دقیقه در هر کیلومتر.',
        priority=Task.Priority.MEDIUM,
        category=health_cat,
        status=Task.Status.COMPLETED,
        due_date=today_start - datetime.timedelta(hours=2),
        due_time='07:00',
        completed_at=now
    )

    # Task 3: Work task in progress
    t3 = Task.objects.create(
        user=user,
        title='نهایی‌سازی دیزاین سیستم فریلنسری',
        description='خروجی گرفتن توکن‌های SVG آیکون‌ها و همگام‌سازی کتابخانه فیگما.',
        priority=Task.Priority.HIGH,
        category=work_cat,
        status=Task.Status.IN_PROGRESS,
        due_date=today_start + datetime.timedelta(hours=8),
        due_time='17:00'
    )

    # Task 4: Recurring monthly bill
    rule4 = RecurringRule.objects.create(
        user=user,
        frequency=RecurringRule.Frequency.MONTHLY,
        interval=1,
        start_date=today_start + datetime.timedelta(days=1)
    )
    Task.objects.create(
        user=user,
        title='پرداخت قبض برق و اینترنت فیبر نوری',
        description='بررسی پیامک شناسه قبض و پرداخت از درگاه بانک.',
        priority=Task.Priority.HIGH,
        category=finance_cat,
        due_date=today_start + datetime.timedelta(days=1),
        due_time='11:00',
        is_recurring=True,
        recurring_rule=rule4
    )

    # Task 5: Overdue task
    Task.objects.create(
        user=user,
        title='مطالعه فصل ۳ کتاب طراحی سیستم‌های مقیاس‌پذیر',
        description='تمرکز بر معماری کش توزیع‌شده و استراتژی‌های Cache Consistency.',
        priority=Task.Priority.MEDIUM,
        category=learn_cat,
        due_date=today_start - datetime.timedelta(days=1),
        due_time='21:00'
    )

    print("Seeding demo transactions...")
    food_fcat = FinanceCategory.objects.filter(user=user, name__contains='خوراک').first()
    sub_fcat = FinanceCategory.objects.filter(user=user, name__contains='اشتراک').first()
    salary_fcat = FinanceCategory.objects.filter(user=user, name__contains='حقوق').first()
    freelance_fcat = FinanceCategory.objects.filter(user=user, name__contains='پروژه').first()
    housing_fcat = FinanceCategory.objects.filter(user=user, name__contains='مسکن').first()

    account = PaymentAccount.objects.filter(user=user).first()

    Transaction.objects.create(
        user=user,
        type=Transaction.TransactionType.EXPENSE,
        amount=385000,
        category=food_fcat,
        payment_account=account,
        date=now - datetime.timedelta(hours=3),
        description='خرید میوه و مواد غذایی روزانه'
    )

    Transaction.objects.create(
        user=user,
        type=Transaction.TransactionType.EXPENSE,
        amount=149000,
        category=sub_fcat,
        payment_account=account,
        date=now - datetime.timedelta(hours=6),
        description='تمدید اشتراک فضای ابری و هوش مصنوعی'
    )

    Transaction.objects.create(
        user=user,
        type=Transaction.TransactionType.INCOME,
        amount=12500000,
        category=freelance_fcat,
        payment_account=account,
        date=now - datetime.timedelta(days=1),
        description='پیش‌پرداخت پروژه طراحی وب‌اپلیکیشن'
    )

    Transaction.objects.create(
        user=user,
        type=Transaction.TransactionType.INCOME,
        amount=35000000,
        category=salary_fcat,
        payment_account=account,
        date=now - datetime.timedelta(days=12),
        description='واریز حقوق ثابت ماهیانه'
    )

    Transaction.objects.create(
        user=user,
        type=Transaction.TransactionType.EXPENSE,
        amount=12000000,
        category=housing_fcat,
        payment_account=account,
        date=now - datetime.timedelta(days=12),
        description='اجاره بهای ماه جاری'
    )

    print("Demo seed completed successfully!")

if __name__ == '__main__':
    seed_demo()
