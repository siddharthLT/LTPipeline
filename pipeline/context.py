import datetime

from django.conf import settings
from django.utils.functional import SimpleLazyObject

from .models import Task


def app_mode(request):
    """Which half of the product this deployment serves, for the sidebar and the login page."""
    mode = settings.APP_MODE
    return {'app_mode': mode, 'show_pipeline': mode in ('all', 'pipeline'), 'show_usage': mode in ('all', 'usage'), 'usage_only': mode == 'usage',
            'pipeline_url': settings.PIPELINE_URL, 'usage_url': settings.USAGE_URL}


def pending_actions(request):
    """Every open next action across all accounts, for the right-hand panel."""
    if settings.APP_MODE in ('usage', 'sharepoint') or not request.user.is_authenticated:
        return {}
    # Lazy, so pages that do not show the panel (the edit dialogs) never run the query. The panel reads only the fields named
    # here; add any other field it starts to show, or each row will fetch it separately.
    return {
        'pending_actions': SimpleLazyObject(lambda: list(
            Task.objects.filter(done=False).select_related('account').only('title', 'owner', 'due_date', 'account__name'))),
        'today_date': datetime.date.today(),
    }
