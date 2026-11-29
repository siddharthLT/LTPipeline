from functools import wraps

from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import urlencode
from django.views.decorators.cache import never_cache


def portal_required(portal):
    """Sign-in required. The Lunartree team may open every portal page; a customer login only the portal it was created for."""
    def deco(view):
        @wraps(view)
        @never_cache
        def inner(request, *args, **kwargs):
            user = request.user
            if not user.is_authenticated:
                return redirect(reverse('sharepoint:login') + '?' + urlencode({'next': request.path}))
            if user.is_external and user.portal != portal:
                return render(request, 'sharepoint/denied.html', status=403)
            response = view(request, *args, **kwargs)
            response['X-Robots-Tag'] = 'noindex, nofollow'
            return response
        return inner
    return deco
