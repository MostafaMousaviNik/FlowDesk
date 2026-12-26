import json
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.utils.dateparse import parse_datetime, parse_date
from django.utils import timezone
from apps.tasks.models import Task, TaskCategory, Tag, Subtask
from apps.finance.models import Transaction, FinanceCategory, PaymentAccount

@login_required
@csrf_exempt
def import_legacy_json_view(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)

    try:
        data = json.loads(request.body)
        raw_tasks = data.get('tasks', data.get('pulse_tasks', []))
        raw_txs = data.get('transactions', data.get('pulse_txs', []))

        user = request.user
        imported_tasks = 0
        imported_txs = 0

        # Import Tasks
        for t in raw_tasks:
            title = t.get('title')
            if not title:
                continue

            category_name = t.get('category')
            category = None
            if category_name:
                category, _ = TaskCategory.objects.get_or_create(
                    user=user,
                    name=category_name,
                    defaults={'color': '#6366f1', 'icon': 'folder'}
                )

            due_str = t.get('dueDate')
            due_date = None
            if due_str:
                due_date = parse_datetime(due_str) or parse_date(due_str)
                if due_date:
                    if not hasattr(due_date, 'hour'):
                        due_date = timezone.make_aware(timezone.datetime.combine(due_date, timezone.datetime.min.time()))
                    elif timezone.is_naive(due_date):
                        due_date = timezone.make_aware(due_date)

            task = Task.objects.create(
                user=user,
                title=title,
                description=t.get('description'),
                status=Task.Status.COMPLETED if t.get('status') == 'completed' else Task.Status.TODO,
                priority=t.get('priority', Task.Priority.MEDIUM),
                category=category,
                due_date=due_date,
                due_time=t.get('dueTime'),
                is_recurring=bool(t.get('isRecurring', False)),
                completed_at=timezone.now() if t.get('status') == 'completed' else None
            )

            # Subtasks
            for st in t.get('subtasks', []):
                st_title = st if isinstance(st, str) else st.get('title')
                if st_title:
                    Subtask.objects.create(
                        task=task,
                        title=st_title,
                        is_completed=st.get('isCompleted', False) if isinstance(st, dict) else False
                    )

            # Tags
            for tag_name in t.get('tags', []):
                if tag_name:
                    tag, _ = Tag.objects.get_or_create(user=user, name=tag_name)
                    task.tags.add(tag)

            imported_tasks += 1

        # Import Transactions
        for tx in raw_txs:
            amount = tx.get('amount')
            if not amount:
                continue

            category_name = tx.get('category')
            category = None
            tx_type = FinanceCategory.CategoryType.INCOME if tx.get('type') == 'income' else FinanceCategory.CategoryType.EXPENSE
            if category_name:
                category, _ = FinanceCategory.objects.get_or_create(
                    user=user,
                    name=category_name,
                    defaults={'type': tx_type, 'color': '#10b981' if tx_type == 'income' else '#f97316'}
                )

            account_name = tx.get('paymentAccount', 'حساب اصلی')
            account, _ = PaymentAccount.objects.get_or_create(
                user=user,
                name=account_name,
                defaults={'type': PaymentAccount.AccountType.BANK}
            )

            date_str = tx.get('date')
            tx_date = timezone.now()
            if date_str:
                parsed = parse_datetime(date_str) or parse_date(date_str)
                if parsed:
                    if not hasattr(parsed, 'hour'):
                        tx_date = timezone.make_aware(timezone.datetime.combine(parsed, timezone.datetime.min.time()))
                    elif timezone.is_naive(parsed):
                        tx_date = timezone.make_aware(parsed)
                    else:
                        tx_date = parsed

            Transaction.objects.create(
                user=user,
                type=tx_type,
                amount=amount,
                category=category,
                payment_account=account,
                date=tx_date,
                description=tx.get('description')
            )
            imported_txs += 1

        return JsonResponse({
            'success': True,
            'imported': {
                'tasks': imported_tasks,
                'transactions': imported_txs
            }
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)
