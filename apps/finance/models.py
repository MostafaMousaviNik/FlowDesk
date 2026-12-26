import uuid
from django.db import models
from django.conf import settings
from apps.tasks.models import Task

class FinanceCategory(models.Model):
    class CategoryType(models.TextChoices):
        EXPENSE = 'expense', 'Expense (هزینه)'
        INCOME = 'income', 'Income (درآمد)'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='finance_categories')
    name = models.CharField(max_length=100)
    type = models.CharField(max_length=10, choices=CategoryType.choices, default=CategoryType.EXPENSE)
    color = models.CharField(max_length=7, default="#10b981")
    icon = models.CharField(max_length=50, default="dollar-sign")

    class Meta:
        verbose_name_plural = 'Finance Categories'

    def __str__(self):
        return f"{self.name} ({self.get_type_display()})"

class PaymentAccount(models.Model):
    class AccountType(models.TextChoices):
        CASH = 'cash', 'Cash (نقدی)'
        BANK = 'bank', 'Bank Account (حساب بانکی)'
        CREDIT_CARD = 'credit_card', 'Credit Card (کارت اعتباری)'
        WALLET = 'wallet', 'Digital Wallet (کیف پول)'
        OTHER = 'other', 'Other (سایر)'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='payment_accounts')
    name = models.CharField(max_length=100)
    type = models.CharField(max_length=15, choices=AccountType.choices, default=AccountType.BANK)
    is_default = models.BooleanField(default=False)

    def __str__(self):
        return self.name

class Transaction(models.Model):
    class TransactionType(models.TextChoices):
        EXPENSE = 'expense', 'Expense (هزینه)'
        INCOME = 'income', 'Income (درآمد)'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='transactions')
    type = models.CharField(max_length=10, choices=TransactionType.choices, default=TransactionType.EXPENSE)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    currency = models.CharField(max_length=10, default='تومان')
    category = models.ForeignKey(FinanceCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='transactions')
    payment_account = models.ForeignKey(PaymentAccount, on_delete=models.SET_NULL, null=True, blank=True, related_name='transactions')
    date = models.DateTimeField()
    description = models.CharField(max_length=255, null=True, blank=True)
    linked_task = models.ForeignKey(Task, on_delete=models.SET_NULL, null=True, blank=True, related_name='linked_transactions')
    is_recurring = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"{self.get_type_display()} {self.amount} - {self.description or 'No description'}"

class Reminder(models.Model):
    class ReminderStatus(models.TextChoices):
        PENDING = 'pending', 'Pending'
        SENT = 'sent', 'Sent'
        DISMISSED = 'dismissed', 'Dismissed'
        SNOOZED = 'snoozed', 'Snoozed'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    task = models.ForeignKey(Task, on_delete=models.CASCADE, null=True, blank=True, related_name='reminders')
    transaction = models.ForeignKey(Transaction, on_delete=models.CASCADE, null=True, blank=True, related_name='reminders')
    remind_at = models.DateTimeField()
    offset_minutes_before = models.IntegerField(default=0)
    status = models.CharField(max_length=15, choices=ReminderStatus.choices, default=ReminderStatus.PENDING)
    snoozed_until = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Reminder at {self.remind_at} ({self.status})"
