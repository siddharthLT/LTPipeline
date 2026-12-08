from django.contrib import admin

from .models import TeamPortal, TeamSetupResponse

admin.site.register(TeamPortal)


@admin.register(TeamSetupResponse)
class TeamSetupResponseAdmin(admin.ModelAdmin):
    list_display = ('portal', 'updated_at', 'updated_by')
    readonly_fields = ('created_at', 'updated_at', 'updated_by')
