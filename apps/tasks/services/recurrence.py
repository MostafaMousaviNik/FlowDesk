import datetime
from django.utils import timezone
from apps.tasks.models import Task, RecurringRule, RecurringException

class VirtualTaskOccurrence:
    def __init__(self, rule, template_task, occurrence_date):
        self.id = f"virtual_{rule.id}_{occurrence_date.strftime('%Y-%m-%d')}"
        self.is_virtual = True
        self.virtual_rule_id = rule.id
        self.parent_recurring_task_id = rule.id
        self.title = template_task.title
        self.description = template_task.description
        self.notes = template_task.notes
        self.status = Task.Status.TODO
        self.priority = template_task.priority
        self.category = template_task.category
        self.due_date = occurrence_date
        self.due_time = template_task.due_time
        self.estimated_duration_minutes = template_task.estimated_duration_minutes
        self.focus_level = template_task.focus_level
        self.location = template_task.location
        self.url = template_task.url
        self.is_recurring = True
        self.subtasks = template_task.subtasks.all() if hasattr(template_task, 'subtasks') else []
        self.tags = template_task.tags.all() if hasattr(template_task, 'tags') else []

def expand_recurring_rules(user, start_dt, end_dt):
    """
    Expands recurring rules into in-memory virtual task instances
    within [start_dt, end_dt] without database bloat.
    """
    active_rules = RecurringRule.objects.filter(user=user).prefetch_related('exceptions', 'tasks__subtasks', 'tasks__tags', 'tasks__category')
    completed_physical = Task.objects.filter(
        user=user,
        parent_recurring_task_id__isnull=False
    )
    completed_keys = {
        (str(t.parent_recurring_task_id), t.due_date.strftime('%Y-%m-%d') if t.due_date else ''): t
        for t in completed_physical
    }

    occurrences = []

    for rule in active_rules:
        template_task = rule.tasks.first()
        if not template_task:
            continue

        rule_start = rule.start_date
        rule_end = rule.end_date or (timezone.now() + datetime.timedelta(days=365 * 2))

        eff_start = max(rule_start, start_dt)
        eff_end = min(rule_end, end_dt)

        if eff_start > eff_end:
            continue

        current = eff_start.replace(hour=0, minute=0, second=0, microsecond=0)
        max_iterations = 365
        iterations = 0

        while current <= eff_end and iterations < max_iterations:
            iterations += 1
            matches = False
            weekday = current.weekday() # Monday=0, Sunday=6

            if rule.frequency == RecurringRule.Frequency.DAILY:
                days_diff = (current.date() - rule_start.date()).days
                if days_diff >= 0 and days_diff % rule.interval == 0:
                    matches = True
            elif rule.frequency == RecurringRule.Frequency.WEEKDAY:
                # Mon-Fri: 0-4 or Sat-Wed depending on standard
                if weekday in [0, 1, 2, 3, 4]:
                    matches = True
            elif rule.frequency == RecurringRule.Frequency.WEEKLY:
                days_of_week = rule.days_of_week if rule.days_of_week else [rule_start.weekday()]
                if weekday in days_of_week:
                    matches = True
            elif rule.frequency == RecurringRule.Frequency.MONTHLY:
                target_day = rule.day_of_month or rule_start.day
                if current.day == target_day:
                    matches = True
            elif rule.frequency == RecurringRule.Frequency.CUSTOM:
                days_diff = (current.date() - rule_start.date()).days
                if days_diff >= 0 and days_diff % rule.interval == 0:
                    matches = True

            if matches and current >= eff_start:
                date_key = current.strftime('%Y-%m-%d')

                # Check exceptions
                exception = rule.exceptions.filter(original_date__date=current.date()).first()
                if exception and exception.action == RecurringException.Action.SKIP:
                    current += datetime.timedelta(days=1)
                    continue

                # Check if already completed physically
                if (str(rule.id), date_key) not in completed_keys:
                    occurrences.append(VirtualTaskOccurrence(rule, template_task, current))

            current += datetime.timedelta(days=1)

    return occurrences
