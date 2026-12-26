import uuid
from django.db import models
from django.conf import settings

class TaskCategory(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='task_categories')
    name = models.CharField(max_length=100)
    color = models.CharField(max_length=7, default="#6366f1")
    icon = models.CharField(max_length=50, default="folder")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Task Categories'

    def __str__(self):
        return self.name

class Tag(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tags')
    name = models.CharField(max_length=50)
    color = models.CharField(max_length=7, default="#64748b")

    def __str__(self):
        return self.name

class RecurringRule(models.Model):
    class Frequency(models.TextChoices):
        DAILY = 'daily', 'Daily (روزانه)'
        WEEKDAY = 'weekday', 'Weekday (روزهای کاری)'
        WEEKLY = 'weekly', 'Weekly (هفتگی)'
        MONTHLY = 'monthly', 'Monthly (ماهانه)'
        CUSTOM = 'custom', 'Custom (سفارشی)'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='recurring_rules')
    frequency = models.CharField(max_length=10, choices=Frequency.choices, default=Frequency.DAILY)
    interval = models.PositiveIntegerField(default=1)
    days_of_week = models.JSONField(default=list, blank=True)  # [0, 1, 2...] 0=Saturday or Sunday
    day_of_month = models.PositiveIntegerField(null=True, blank=True)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.get_frequency_display()} (every {self.interval})"

class RecurringException(models.Model):
    class Action(models.TextChoices):
        SKIP = 'skip', 'Skip'
        RESCHEDULE = 'reschedule', 'Reschedule'
        MODIFY = 'modify', 'Modify'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    recurring_rule = models.ForeignKey(RecurringRule, on_delete=models.CASCADE, related_name='exceptions')
    original_date = models.DateTimeField()
    action = models.CharField(max_length=15, choices=Action.choices, default=Action.SKIP)
    new_date = models.DateTimeField(null=True, blank=True)

class Task(models.Model):
    class Priority(models.TextChoices):
        LOW = 'low', 'Low (کم)'
        MEDIUM = 'medium', 'Medium (متوسط)'
        HIGH = 'high', 'High (زیاد)'
        URGENT = 'urgent', 'Urgent (فوری)'

    class Status(models.TextChoices):
        TODO = 'todo', 'To Do (انجام‌نشده)'
        IN_PROGRESS = 'in_progress', 'In Progress (در حال انجام)'
        COMPLETED = 'completed', 'Completed (انجام‌شده)'
        CANCELLED = 'cancelled', 'Cancelled (لغوشده)'

    class FocusLevel(models.TextChoices):
        LOW = 'low', 'Low'
        MEDIUM = 'medium', 'Medium'
        HIGH = 'high', 'High'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)
    notes = models.TextField(null=True, blank=True)
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.TODO)
    priority = models.CharField(max_length=10, choices=Priority.choices, default=Priority.MEDIUM)
    category = models.ForeignKey(TaskCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='tasks')
    tags = models.ManyToManyField(Tag, blank=True, related_name='tasks')

    due_date = models.DateTimeField(null=True, blank=True)
    due_time = models.CharField(max_length=5, null=True, blank=True) # "HH:mm"
    estimated_duration_minutes = models.PositiveIntegerField(null=True, blank=True)
    focus_level = models.CharField(max_length=10, choices=FocusLevel.choices, default=FocusLevel.MEDIUM)
    location = models.CharField(max_length=255, null=True, blank=True)
    url = models.URLField(null=True, blank=True)
    cancel_reason = models.CharField(max_length=255, null=True, blank=True)

    is_recurring = models.BooleanField(default=False)
    recurring_rule = models.ForeignKey(RecurringRule, on_delete=models.SET_NULL, null=True, blank=True, related_name='tasks')
    parent_recurring_task_id = models.UUIDField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    @property
    def is_overdue(self):
        if not self.due_date or self.status == self.Status.COMPLETED:
            return False
        from django.utils import timezone
        return self.due_date < timezone.now()

class Subtask(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='subtasks')
    title = models.CharField(max_length=255)
    is_completed = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['sort_order']

    def __str__(self):
        return self.title

class TaskDependency(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='dependencies')
    depends_on_task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='prerequisite_for')
