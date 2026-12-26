from django.contrib import admin
from .models import FinanceCategory, PaymentAccount, Transaction, Reminder

@admin.register(FinanceCategory)
class FinanceCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'type', 'color', 'icon')
    list_filter = ('type', 'user')
    search_fields = ('name', 'user__username')

@admin.register(PaymentAccount)
class PaymentAccountAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'type', 'is_default')
    list_filter = ('type', 'is_default', 'user')
    search_fields = ('name', 'user__username')

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('description', 'user', 'type', 'amount', 'currency', 'category', 'payment_account', 'date')
    list_filter = ('type', 'category', 'payment_account', 'user')
    search_fields = ('description', 'user__username', 'amount')
    date_hierarchy = 'date'

@admin.register(Reminder)
class ReminderAdmin(admin.ModelAdmin):
    list_display = ('id', 'remind_at', 'status', 'task', 'transaction', 'snoozed_until')
    list_filter = ('status', 'remind_at')
    search_fields = ('task__title', 'transaction__description')
