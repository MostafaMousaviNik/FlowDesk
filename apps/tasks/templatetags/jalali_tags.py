from django import template
import jdatetime

register = template.Library()

PERSIAN_DIGITS = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')

PERSIAN_MONTHS = [
    'فروردین', 'اردیبهشت', 'خرداد',
    'تیر', 'مرداد', 'شهریور',
    'مهر', 'آبان', 'آذر',
    'دی', 'بهمن', 'اسفند'
]

@register.filter(name='to_persian_num')
def to_persian_num(value):
    if value is None or value == '':
        return ''
    return str(value).translate(PERSIAN_DIGITS)

@register.filter(name='to_jalali')
def to_jalali(dt, fmt="%Y/%m/%d - %H:%M"):
    if not dt:
        return ''
    try:
        j_dt = jdatetime.datetime.fromgregorian(datetime=dt)
        return j_dt.strftime(fmt).translate(PERSIAN_DIGITS)
    except Exception:
        return str(dt)

@register.filter(name='to_jalali_date')
def to_jalali_date(dt, fmt="%d %B"):
    if not dt:
        return ''
    try:
        j_dt = jdatetime.datetime.fromgregorian(datetime=dt)
        # Custom Persian format
        month_name = PERSIAN_MONTHS[j_dt.month - 1]
        day = str(j_dt.day).translate(PERSIAN_DIGITS)
        return f"{day} {month_name}"
    except Exception:
        return str(dt)

@register.filter(name='currency_format')
def currency_format(amount, locale='fa'):
    if amount is None:
        return '۰' if locale == 'fa' else '0'
    try:
        val = int(amount) if float(amount).is_integer() else float(amount)
        formatted = f"{val:,.0f}" if isinstance(val, int) else f"{val:,.2f}"
        if locale == 'fa':
            return formatted.translate(PERSIAN_DIGITS)
        return formatted
    except Exception:
        return str(amount)

@register.filter(name='priority_theme')
def priority_theme(priority):
    themes = {
        'urgent': 'bg-rose-500/10 text-rose-500 border-rose-500/20',
        'high': 'bg-amber-500/10 text-amber-500 border-amber-500/20',
        'medium': 'bg-blue-500/10 text-blue-500 border-blue-500/20',
        'low': 'bg-zinc-500/10 text-zinc-400 border-zinc-500/20',
    }
    return themes.get(priority, themes['medium'])

@register.filter(name='priority_label')
def priority_label(priority):
    labels = {
        'urgent': 'فوری',
        'high': 'زیاد',
        'medium': 'متوسط',
        'low': 'کم',
    }
    return labels.get(priority, 'متوسط')
