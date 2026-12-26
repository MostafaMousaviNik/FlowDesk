"""
Pulse v2 URL Configuration
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('apps.accounts.urls', namespace='accounts')),
    path('', include('apps.tasks.urls', namespace='tasks')),
    path('finance/', include('apps.finance.urls', namespace='finance')),
    path('notifications/', include('apps.notifications.urls', namespace='notifications')),
    path('migration/', include('apps.migration.urls', namespace='migration')),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
