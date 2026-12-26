from django.urls import path
from . import views

app_name = 'migration'

urlpatterns = [
    path('import-legacy-json/', views.import_legacy_json_view, name='import_legacy_json'),
]
