from django.conf import settings
from django.contrib import messages
from django.contrib.auth import logout
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from accounts import otp

from .decorators import portal_required

MESSAGES = {
    otp.DENIED: 'Access denied. This email address is not allowed to sign in.',
    otp.TOO_MANY: 'Too many codes requested for this address. Please wait a few minutes and try again.',
    otp.WAIT: 'A code was just sent. Please wait a moment before asking for another.',
    otp.SEND_FAILED: 'We could not send the code. Please try again in a moment.',
}


def _landing(request):
    nxt = request.session.get('otp_next', '')
    if nxt and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        return nxt
    return settings.LOGIN_REDIRECT_URL


@never_cache
def login_view(request):
    if request.user.is_authenticated:
        return redirect(settings.LOGIN_REDIRECT_URL)
    nxt = request.GET.get('next')
    if nxt:
        request.session['otp_next'] = nxt
    error, status, email = '', 200, ''
    if request.method == 'POST':
        email = (request.POST.get('email') or '').strip()
        result = otp.request_code(email)
        if result is None:
            request.session['otp_email'] = otp.clean(email)
            return redirect('sharepoint:code')
        error, status = MESSAGES[result], 403 if result == otp.DENIED else 200
    return render(request, 'sharepoint/login.html', {'error': error, 'email': email}, status=status)


@never_cache
def code_view(request):
    if request.user.is_authenticated:
        return redirect(settings.LOGIN_REDIRECT_URL)
    email = request.session.get('otp_email')
    if not email:
        return redirect('sharepoint:login')
    error = ''
    if request.method == 'POST':
        if otp.verify(request, email, request.POST.get('code')):
            target = _landing(request)
            request.session.pop('otp_email', None)
            request.session.pop('otp_next', None)
            return redirect(target)
        error = 'That code is wrong or has expired. Check the latest email, or send a new code.'
    return render(request, 'sharepoint/code.html', {'error': error, 'email': email}, status=400 if error else 200)


@require_POST
def resend_view(request):
    email = request.session.get('otp_email')
    if not email:
        return redirect('sharepoint:login')
    result = otp.request_code(email)
    messages.info(request, MESSAGES[result] if result else 'A new code is on its way.')
    return redirect('sharepoint:code')


@require_POST
def logout_view(request):
    logout(request)
    return redirect('sharepoint:login')


@portal_required('stevanato')
def stevanato_setup(request):
    return render(request, 'sharepoint/stevanato_setup.html')


def home(request):
    return redirect(settings.LOGIN_REDIRECT_URL if request.user.is_authenticated else 'sharepoint:login')
