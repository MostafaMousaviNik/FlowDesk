import datetime
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.http import HttpResponse
from django.db.models import Sum, Q
import jdatetime
from .models import Task, TaskCategory, Tag, Subtask, RecurringRule
from .services.recurrence import expand_recurring_rules
from apps.finance.models import Transaction

@login_required
def dashboard_view(request):
    user = request.user
    now = timezone.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = now.replace(hour=23, minute=59, second=59, microsecond=999)

    # 1. Today's physical tasks + expanded virtual recurrences
    today_tasks_qs = Task.objects.filter(
        user=user,
        due_date__gte=today_start,
        due_date__lte=today_end
    ).select_related('category').prefetch_related('subtasks', 'tags')

    virtual_today = expand_recurring_rules(user, today_start, today_end)
    today_tasks = list(today_tasks_qs) + virtual_today

    completed_today_count = sum(1 for t in today_tasks if t.status == Task.Status.COMPLETED)
    total_today_count = len(today_tasks)

    # 2. Overdue tasks
    overdue_tasks = Task.objects.filter(
        user=user,
        due_date__lt=today_start
    ).exclude(status=Task.Status.COMPLETED).select_related('category')
    overdue_count = overdue_tasks.count()

    # 3. Financial Metrics (Today, This Week, This Month)
    start_of_week = today_start - datetime.timedelta(days=today_start.weekday())
    start_of_month = today_start.replace(day=1)

    today_expenses = Transaction.objects.filter(
        user=user,
        type=Transaction.TransactionType.EXPENSE,
        date__gte=today_start
    ).aggregate(Sum('amount'))['amount__sum'] or 0

    week_expenses = Transaction.objects.filter(
        user=user,
        type=Transaction.TransactionType.EXPENSE,
        date__gte=start_of_week
    ).aggregate(Sum('amount'))['amount__sum'] or 0

    month_txs = Transaction.objects.filter(user=user, date__gte=start_of_month)
    month_expenses = month_txs.filter(type=Transaction.TransactionType.EXPENSE).aggregate(Sum('amount'))['amount__sum'] or 0
    month_income = month_txs.filter(type=Transaction.TransactionType.INCOME).aggregate(Sum('amount'))['amount__sum'] or 0
    net_balance = month_income - month_expenses

    days_in_month = max(1, now.day)
    avg_daily_spending = float(month_expenses) / days_in_month
    today_expenses_float = float(today_expenses)

    # 4. Smart Insights Generator
    insights = []
    if overdue_count > 0:
        insights.append({
            'type': 'warning',
            'title': 'وظایف معوقه نیازمند اقدام',
            'text': f'شما {overdue_count} وظیفه معوقه دارید. پیشنهاد می‌شود آن‌ها را تعیین تکلیف یا زمان‌بندی مجدد کنید.'
        })
    if today_expenses_float > avg_daily_spending * 1.3 and today_expenses_float > 0:
        insights.append({
            'type': 'warning',
            'title': 'مخارج بالاتر از میانگین روزانه',
            'text': f'هزینه‌کرد امروز ({today_expenses_float:,.0f} {user.currency_symbol}) بیشتر از میانگین روزانه ماه ({avg_daily_spending:,.0f} {user.currency_symbol}) است.'
        })
    elif today_expenses_float == 0:
        insights.append({
            'type': 'positive',
            'title': 'بدون هزینه تا این لحظه',
            'text': 'امروز هنوز هزینه‌ای ثبت نکرده‌اید. مدیریت مالی عالی!'
        })

    # Recent Transactions
    recent_transactions = Transaction.objects.filter(user=user).select_related('category')[:5]
    categories = TaskCategory.objects.filter(user=user)

    context = {
        'today_tasks': today_tasks,
        'completed_today_count': completed_today_count,
        'total_today_count': total_today_count,
        'overdue_count': overdue_count,
        'today_expenses': today_expenses,
        'week_expenses': week_expenses,
        'month_expenses': month_expenses,
        'month_income': month_income,
        'net_balance': net_balance,
        'avg_daily_spending': avg_daily_spending,
        'insights': insights,
        'recent_transactions': recent_transactions,
        'categories': categories,
    }
    return render(request, 'tasks/dashboard.html', context)

@login_required
def tasks_view(request):
    user = request.user
    tab = request.GET.get('tab', 'today')
    priority = request.GET.get('priority')
    category_id = request.GET.get('category')
    search = request.GET.get('search')

    now = timezone.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = now.replace(hour=23, minute=59, second=59, microsecond=999)
    start_of_week = today_start - datetime.timedelta(days=today_start.weekday())
    end_of_week = start_of_week + datetime.timedelta(days=6, hours=23, minutes=59)

    tasks_qs = Task.objects.filter(user=user).select_related('category').prefetch_related('subtasks', 'tags')

    if tab == 'today':
        tasks_qs = tasks_qs.filter(due_date__gte=today_start, due_date__lte=today_end)
        virtual_tasks = expand_recurring_rules(user, today_start, today_end)
    elif tab == 'week':
        tasks_qs = tasks_qs.filter(due_date__gte=start_of_week, due_date__lte=end_of_week)
        virtual_tasks = expand_recurring_rules(user, start_of_week, end_of_week)
    elif tab == 'overdue':
        tasks_qs = tasks_qs.filter(due_date__lt=today_start).exclude(status=Task.Status.COMPLETED)
        virtual_tasks = []
    elif tab == 'completed':
        tasks_qs = tasks_qs.filter(status=Task.Status.COMPLETED)
        virtual_tasks = []
    else: # all
        virtual_tasks = []

    if priority:
        tasks_qs = tasks_qs.filter(priority=priority)
        virtual_tasks = [vt for vt in virtual_tasks if vt.priority == priority]
    if category_id:
        tasks_qs = tasks_qs.filter(category_id=category_id)
        virtual_tasks = [vt for vt in virtual_tasks if str(vt.category.id if vt.category else '') == str(category_id)]
    if search:
        tasks_qs = tasks_qs.filter(Q(title__icontains=search) | Q(description__icontains=search))
        virtual_tasks = [vt for vt in virtual_tasks if search.lower() in vt.title.lower()]

    tasks = list(tasks_qs) + virtual_tasks
    categories = TaskCategory.objects.filter(user=user)

    context = {
        'tasks': tasks,
        'categories': categories,
        'current_tab': tab,
        'current_priority': priority or 'all',
        'current_category': category_id or 'all',
    }

    if request.htmx:
        return render(request, 'tasks/partials/task_list.html', context)

    return render(request, 'tasks/tasks.html', context)

@login_required
def toggle_task_view(request, task_id):
    user = request.user
    task_id_str = str(task_id)

    # Handle Virtual Task Completion
    if task_id_str.startswith('virtual_'):
        parts = task_id_str.split('_')
        rule_id = parts[1]
        date_str = parts[2]

        rule = get_object_or_404(RecurringRule, id=rule_id, user=user)
        template = rule.tasks.first()
        if not template:
            return HttpResponse(status=404)

        due_date = timezone.datetime.fromisoformat(date_str)
        if not timezone.is_aware(due_date):
            due_date = timezone.make_aware(due_date)

        task = Task.objects.create(
            user=user,
            title=template.title,
            description=template.description,
            notes=template.notes,
            status=Task.Status.COMPLETED,
            priority=template.priority,
            category=template.category,
            due_date=due_date,
            due_time=template.due_time,
            estimated_duration_minutes=template.estimated_duration_minutes,
            focus_level=template.focus_level,
            is_recurring=True,
            parent_recurring_task_id=rule.id,
            completed_at=timezone.now()
        )
    else:
        task = get_object_or_404(Task, id=task_id, user=user)
        if task.status == Task.Status.COMPLETED:
            task.status = Task.Status.TODO
            task.completed_at = None
        else:
            task.status = Task.Status.COMPLETED
            task.completed_at = timezone.now()
        task.save()

    if request.htmx:
        return render(request, 'tasks/partials/task_row.html', {'task': task})

    return redirect('tasks:dashboard')

@login_required
def quick_add_task_view(request):
    if request.method == 'POST':
        user = request.user
        title = request.POST.get('title')
        if not title:
            return HttpResponse(status=400)

        description = request.POST.get('description')
        priority = request.POST.get('priority', Task.Priority.MEDIUM)
        category_id = request.POST.get('category_id')
        due_date_str = request.POST.get('due_date')
        due_time = request.POST.get('due_time')
        duration = request.POST.get('estimated_duration_minutes')
        is_recurring = request.POST.get('is_recurring') == 'on'

        category = TaskCategory.objects.filter(id=category_id, user=user).first() if category_id else None

        due_date = None
        if due_date_str:
            try:
                due_date = timezone.datetime.fromisoformat(due_date_str)
                if not timezone.is_aware(due_date):
                    due_date = timezone.make_aware(due_date)
            except Exception:
                due_date = timezone.now()

        recurring_rule = None
        if is_recurring:
            frequency = request.POST.get('frequency', RecurringRule.Frequency.DAILY)
            interval = int(request.POST.get('interval', 1))
            recurring_rule = RecurringRule.objects.create(
                user=user,
                frequency=frequency,
                interval=interval,
                start_date=due_date or timezone.now()
            )

        task = Task.objects.create(
            user=user,
            title=title,
            description=description,
            priority=priority,
            category=category,
            due_date=due_date or timezone.now(),
            due_time=due_time,
            estimated_duration_minutes=int(duration) if duration else None,
            is_recurring=is_recurring,
            recurring_rule=recurring_rule
        )

        # Handle Subtasks
        subtask_titles = request.POST.getlist('subtasks[]')
        for idx, st_title in enumerate(subtask_titles):
            if st_title.strip():
                Subtask.objects.create(task=task, title=st_title.strip(), sort_order=idx)

        if request.htmx:
            return render(request, 'tasks/partials/task_row.html', {'task': task})

        return redirect('tasks:dashboard')

@login_required
def delete_task_view(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.delete()
    if request.htmx:
        return HttpResponse('')
    return redirect('tasks:tasks')

@login_required
def calendar_view(request):
    user = request.user
    now = timezone.now()

    # Jalali Calendar calculations
    j_now = jdatetime.datetime.fromgregorian(datetime=now)
    j_year = int(request.GET.get('year', j_now.year))
    j_month = int(request.GET.get('month', j_now.month))

    j_month_start = jdatetime.date(j_year, j_month, 1)
    g_month_start = j_month_start.togregorian()

    # Days in Jalali month
    days_in_month = 31 if j_month <= 6 else (30 if j_month <= 11 else (30 if j_now.isleap() else 29))

    # Jalali month grid (Saturday is 0, Friday is 6)
    first_weekday = (g_month_start.weekday() + 2) % 7 # Sat=0

    month_days = []
    for _ in range(first_weekday):
        month_days.append(None)

    for day in range(1, days_in_month + 1):
        j_date = jdatetime.date(j_year, j_month, day)
        g_date = j_date.togregorian()
        dt_start = timezone.make_aware(timezone.datetime.combine(g_date, timezone.datetime.min.time()))
        dt_end = timezone.make_aware(timezone.datetime.combine(g_date, timezone.datetime.max.time()))

        day_tasks = Task.objects.filter(user=user, due_date__gte=dt_start, due_date__lte=dt_end)
        day_expenses = Transaction.objects.filter(user=user, type=Transaction.TransactionType.EXPENSE, date__gte=dt_start, date__lte=dt_end).aggregate(Sum('amount'))['amount__sum'] or 0

        month_days.append({
            'day': day,
            'j_date': j_date.strftime('%Y/%m/%d'),
            'g_date': g_date.strftime('%Y-%m-%d'),
            'is_today': (j_date == j_now.date()),
            'tasks_count': day_tasks.count(),
            'expenses_total': day_expenses,
        })

    prev_month = j_month - 1 if j_month > 1 else 12
    prev_year = j_year if j_month > 1 else j_year - 1
    next_month = j_month + 1 if j_month < 12 else 1
    next_year = j_year if j_month < 12 else j_year + 1

    context = {
        'month_days': month_days,
        'j_year': j_year,
        'j_month': j_month,
        'month_name': jdatetime.date(j_year, j_month, 1).strftime('%B'),
        'prev_month': prev_month,
        'prev_year': prev_year,
        'next_month': next_month,
        'next_year': next_year,
    }
    return render(request, 'calendar/view.html', context)
