import json

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import logout
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from accounts import otp

from . import questions
from .decorators import portal_required
from .models import TeamSetupResponse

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


def _saved(response):
    if not response or not response.updated_by:
        return None
    return {'at': response.updated_at.isoformat(), 'by': response.updated_by}


def _option(option, chosen, group_texts):
    out = dict(option, checked=option['key'] in chosen)
    if option['key'].endswith('.' + questions.OTHER):
        name = questions.group_other_name(option['key'])
        out.update(text_name=name, text=group_texts.get(questions.GROUP_OTHERS[name], ''))
    return out


@portal_required('stevanato')
def stevanato_setup(request):
    response = TeamSetupResponse.objects.filter(portal='stevanato').first()
    group_texts = getattr(response, 'filters_group_other', None) or {}
    sections = []
    for section in questions.SECTIONS:
        items = []
        for q in section['questions']:
            value = getattr(response, q['field'], None)
            chosen = value if isinstance(value, list) else [value]
            items.append(dict(q, value=value or '', other=getattr(response, questions.other_field(q['field']), ''),
                              options=[_option(o, chosen, group_texts) for o in q['options']]))
        sections.append(dict(section, questions=items))
    return render(request, 'sharepoint/stevanato_setup.html', {'sections': sections, 'saved': _saved(response)})


@portal_required('stevanato')
@require_POST
def stevanato_save(request):
    """Save only the answers sent, so people filling in different questions do not overwrite each other."""
    try:
        answers = json.loads(request.body)['answers']
        if not isinstance(answers, dict) or not answers:
            raise ValueError('answers')
        cleaned = {name: questions.clean_value(name, value) for name, value in answers.items()}
    except (ValueError, KeyError, TypeError):
        return JsonResponse({'error': 'invalid answers'}, status=400)
    with transaction.atomic():
        TeamSetupResponse.objects.get_or_create(portal='stevanato')
        response = TeamSetupResponse.objects.select_for_update().get(portal='stevanato')
        columns = set()
        for name, value in cleaned.items():
            group = questions.GROUP_OTHERS.get(name)
            if group:
                response.filters_group_other = {**response.filters_group_other, group: value}
                columns.add('filters_group_other')
            else:
                setattr(response, name, value)
                columns.add(name)
        response.updated_by = request.user.email
        response.save(update_fields=[*columns, 'updated_by', 'updated_at'])
    return JsonResponse({'saved': _saved(response)})


def home(request):
    return redirect(settings.LOGIN_REDIRECT_URL if request.user.is_authenticated else 'sharepoint:login')
