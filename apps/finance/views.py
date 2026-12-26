import datetime
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.http import HttpResponse
from django.db.models import Sum
from .models import Transaction, FinanceCategory, PaymentAccount

@login_required
def overview_view(request):
    user = request.user
    now = timezone.now()
    start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    # Filter transactions
    tx_type = request.GET.get('type')
    category_id = request.GET.get('category')
    search = request.GET.get('search')

    transactions = Transaction.objects.filter(user=user).select_related('category', 'payment_account')
    if tx_type:
        transactions = transactions.filter(type=tx_type)
    if category_id:
        transactions = transactions.filter(category_id=category_id)
    if search:
        transactions = transactions.filter(description__icontains=search)

    # Financial Stats (Current Month)
    month_txs = Transaction.objects.filter(user=user, date__gte=start_of_month)
    month_income = month_txs.filter(type=Transaction.TransactionType.INCOME).aggregate(Sum('amount'))['amount__sum'] or 0
    month_expense = month_txs.filter(type=Transaction.TransactionType.EXPENSE).aggregate(Sum('amount'))['amount__sum'] or 0
    net_savings = month_income - month_expense

    # Category Breakdown
    cat_expenses = (
        month_txs.filter(type=Transaction.TransactionType.EXPENSE)
        .values('category__name', 'category__color')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )
    category_breakdown = []
    for item in cat_expenses:
        total = item['total'] or 0
        pct = round((total / month_expense) * 100) if month_expense > 0 else 0
        category_breakdown.append({
            'name': item['category__name'] or 'سایر',
            'color': item['category__color'] or '#6366f1',
            'total': total,
            'percentage': pct,
        })

    categories = FinanceCategory.objects.filter(user=user)
    accounts = PaymentAccount.objects.filter(user=user)

    context = {
        'transactions': transactions[:50],
        'month_income': month_income,
        'month_expense': month_expense,
        'net_savings': net_savings,
        'category_breakdown': category_breakdown,
        'categories': categories,
        'accounts': accounts,
        'current_type': tx_type or 'all',
    }

    if request.htmx:
        return render(request, 'finance/partials/transaction_list.html', context)

    return render(request, 'finance/overview.html', context)

@login_required
def add_transaction_view(request):
    if request.method == 'POST':
        user = request.user
        tx_type = request.POST.get('type', 'expense')
        amount = request.POST.get('amount')
        category_id = request.POST.get('category_id')
        account_id = request.POST.get('account_id')
        description = request.POST.get('description')
        date_str = request.POST.get('date')

        tx_date = timezone.now()
        if date_str:
            try:
                tx_date = timezone.datetime.fromisoformat(date_str)
                if not timezone.is_aware(tx_date):
                    tx_date = timezone.make_aware(tx_date)
            except Exception:
                pass

        category = FinanceCategory.objects.filter(id=category_id, user=user).first() if category_id else None
        account = PaymentAccount.objects.filter(id=account_id, user=user).first() if account_id else None

        tx = Transaction.objects.create(
            user=user,
            type=tx_type,
            amount=amount,
            category=category,
            payment_account=account,
            date=tx_date,
            description=description
        )

        if request.htmx:
            return render(request, 'finance/partials/transaction_row.html', {'tx': tx})

        return redirect('finance:overview')

@login_required
def delete_transaction_view(request, transaction_id):
    tx = get_object_or_404(Transaction, id=transaction_id, user=request.user)
    tx.delete()
    if request.htmx:
        return HttpResponse('')
    return redirect('finance:overview')
