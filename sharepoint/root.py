"""The whole URL space of a sharepoint deployment: no pipeline, no usage, no admin."""
from django.urls import include, path

urlpatterns = [path('', include('sharepoint.urls'))]
