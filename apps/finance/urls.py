from django.urls import path
from . import views

app_name = 'finance'

urlpatterns = [
    path('', views.overview_view, name='overview'),
    path('add/', views.add_transaction_view, name='add_transaction'),
    path('<uuid:transaction_id>/delete/', views.delete_transaction_view, name='delete_transaction'),
]
