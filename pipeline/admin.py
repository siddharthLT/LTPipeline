from django.contrib import admin, messages

from .models import Account, DigestRecipient, Feature, FeatureGoal, FeatureJTBD, UsageAlias, UsageDigestRecipient, UsageExclusion

admin.site.register(Account)


@admin.register(FeatureGoal)
class FeatureGoalAdmin(admin.ModelAdmin):
    """The goals a feature can serve (G0 to G6). Add or rename them here and they appear in the Feature track dialog."""
    list_display = ('code', 'name')


@admin.register(FeatureJTBD)
class FeatureJTBDAdmin(admin.ModelAdmin):
    """The jobs to be done BioLens addresses. Add or rename them here and they appear in the Feature track dialog."""
    list_display = ('number', 'name')


@admin.register(Feature)
class FeatureAdmin(admin.ModelAdmin):
    list_display = ('title', 'area', 'priority', 'status', 'effort_days', 'owner', 'expected_release')
    list_filter = ('priority', 'status', 'area')
    search_fields = ('title', 'area')


@admin.register(DigestRecipient)
class DigestRecipientAdmin(admin.ModelAdmin):
    """Who gets the pipeline digest. Tick Active for the people who should receive it; the action below sends it right now."""
    list_display = ('email', 'name', 'active', 'created_at')
    list_editable = ('active', 'name')
    list_filter = ('active',)
    search_fields = ('email', 'name')
    actions = ['send_now', 'activate', 'deactivate']

    @admin.action(description='Send the digest now to the selected people')
    def send_now(self, request, queryset):
        from .digest_email import send_digest
        for email, result in send_digest([r.email for r in queryset]):
            if result.startswith('ERROR'):
                self.message_user(request, '%s: %s' % (email, result), messages.ERROR)
            else:
                self.message_user(request, 'Sent to %s' % email, messages.SUCCESS)

    @admin.action(description='Mark selected as active (they will get the digest)')
    def activate(self, request, queryset):
        self.message_user(request, '%d activated' % queryset.update(active=True))

    @admin.action(description='Mark selected as inactive (stop sending)')
    def deactivate(self, request, queryset):
        self.message_user(request, '%d deactivated' % queryset.update(active=False))


@admin.register(UsageExclusion)
class UsageExclusionAdmin(admin.ModelAdmin):
    """Addresses kept out of the usage pages and usage digest. Pages cache PostHog data for up to 5 minutes."""
    list_display = ('email', 'note', 'created_at')
    search_fields = ('email', 'note')


@admin.register(UsageAlias)
class UsageAliasAdmin(admin.ModelAdmin):
    """Link a client's personal address to their account, so their usage counts under it."""
    list_display = ('email', 'account', 'created_at')
    search_fields = ('email', 'account__name')


@admin.register(UsageDigestRecipient)
class UsageDigestRecipientAdmin(admin.ModelAdmin):
    """Who gets the daily usage digest."""
    list_display = ('email', 'name', 'active', 'last_sent_on')
    list_filter = ('active',)
    search_fields = ('email', 'name')
