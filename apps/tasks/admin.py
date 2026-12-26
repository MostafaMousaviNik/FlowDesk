from django.contrib import admin
from .models import TaskCategory, Tag, RecurringRule, RecurringException, Task, Subtask, TaskDependency

class SubtaskInline(admin.TabularInline):
    model = Subtask
    extra = 1

class TaskDependencyInline(admin.TabularInline):
    model = TaskDependency
    fk_name = 'task'
    extra = 1

class RecurringExceptionInline(admin.TabularInline):
    model = RecurringException
    extra = 1

@admin.register(TaskCategory)
class TaskCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'color', 'icon', 'created_at')
    list_filter = ('user',)
    search_fields = ('name', 'user__username')

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'color')
    list_filter = ('user',)
    search_fields = ('name', 'user__username')

@admin.register(RecurringRule)
class RecurringRuleAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'frequency', 'interval', 'start_date', 'end_date')
    list_filter = ('frequency', 'user')
    search_fields = ('user__username',)
    inlines = [RecurringExceptionInline]

@admin.register(RecurringException)
class RecurringExceptionAdmin(admin.ModelAdmin):
    list_display = ('recurring_rule', 'original_date', 'action', 'new_date')
    list_filter = ('action',)

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'status', 'priority', 'category', 'due_date', 'is_recurring', 'completed_at')
    list_filter = ('status', 'priority', 'is_recurring', 'category', 'user')
    search_fields = ('title', 'description', 'notes', 'user__username')
    date_hierarchy = 'due_date'
    inlines = [SubtaskInline, TaskDependencyInline]
    filter_horizontal = ('tags',)

@admin.register(Subtask)
class SubtaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'task', 'is_completed', 'sort_order')
    list_filter = ('is_completed',)
    search_fields = ('title', 'task__title')

@admin.register(TaskDependency)
class TaskDependencyAdmin(admin.ModelAdmin):
    list_display = ('task', 'depends_on_task')
    search_fields = ('task__title', 'depends_on_task__title')
