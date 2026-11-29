from django.conf import settings
from django.contrib import admin
from django.urls import include, path

if settings.APP_MODE == 'sharepoint':
    from sharepoint.root import urlpatterns  # nothing else is reachable on this deployment
else:
    urlpatterns = [
        path('admin/', admin.site.urls),
        path('accounts/', include('accounts.urls')),
        path('', include('pipeline.urls')),
    ]
