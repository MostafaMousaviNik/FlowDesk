from django.urls import path
from . import views

app_name = 'tasks'

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('tasks/', views.tasks_view, name='tasks'),
    path('tasks/add/', views.quick_add_task_view, name='add_task'),
    path('tasks/<str:task_id>/toggle/', views.toggle_task_view, name='toggle'),
    path('tasks/<str:task_id>/delete/', views.delete_task_view, name='delete'),
    path('calendar/', views.calendar_view, name='calendar'),
]
