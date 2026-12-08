from django.urls import path, re_path

from . import copilot, views

app_name = 'sharepoint'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('login/code/', views.code_view, name='code'),
    path('login/resend/', views.resend_view, name='resend'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.home, name='home'),
    re_path(r'^stevanato-lunartree-setup/?$', views.stevanato_setup, name='stevanato_setup'),
    path('stevanato-lunartree-setup/save', views.stevanato_save, name='stevanato_save'),
    re_path(r'^mabion-lunartree-setup/?$', views.mabion_setup, name='mabion_setup'),
    path('mabion-lunartree-setup/save', views.mabion_save, name='mabion_save'),
    re_path(r'^sharepoint-stevanato-copilot/?$', copilot.stevanato_copilot, name='stevanato_copilot'),  # unlinked on purpose
]
