from functools import wraps

from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import urlencode
from django.views.decorators.cache import never_cache

from . import questions
from .models import TeamPortal


def portal_required(view):
    """Sign-in required. The Lunartree team may open every team's page; a customer login only its own.
    The view is called with the TeamPortal named in the address."""
    @wraps(view)
    @never_cache
    def inner(request, slug, *args, **kwargs):
        user = request.user
        if not user.is_authenticated:
            return redirect(reverse('sharepoint:login') + '?' + urlencode({'next': request.path}))
        if user.is_external and user.portal != slug:
            return render(request, 'sharepoint/denied.html', status=403)
        team = TeamPortal.objects.filter(slug=slug).first()
        if not team:
            raise Http404('No such team setup')
        if not questions.sections_for(team):  # every setup is switched off for this team
            return render(request, 'sharepoint/denied.html', status=403)
        response = view(request, team, *args, **kwargs)
        response['X-Robots-Tag'] = 'noindex, nofollow'
        return response
    return inner
