from django.urls import path, re_path

from . import copilot, views

app_name = 'sharepoint'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('login/code/', views.code_view, name='code'),
    path('login/resend/', views.resend_view, name='resend'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.home, name='home'),
    re_path(r'^(?P<slug>[a-z0-9-]+)-lunartree-setup/?$', views.setup, name='setup'),
    re_path(r'^(?P<slug>[a-z0-9-]+)-lunartree-setup/save$', views.setup_save, name='setup_save'),
    re_path(r'^sharepoint-stevanato-copilot/?$', copilot.stevanato_copilot, {'slug': 'stevanato'}, name='stevanato_copilot'),  # unlinked on purpose
]
