import json

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import logout
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from accounts import otp

from . import questions
from .decorators import portal_required
from .models import TeamPortal, TeamSetupResponse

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
    return _default_page(request.user)


def _default_page(user):
    """A customer lands on their own setup page; the Lunartree team on the list of teams."""
    return '/%s-lunartree-setup' % user.portal if user.portal else '/'


@never_cache
def login_view(request):
    if request.user.is_authenticated:
        return redirect(_default_page(request.user))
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
        return redirect(_default_page(request.user))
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


@portal_required
def setup(request, team):
    response = TeamSetupResponse.objects.filter(portal=team.slug).first()
    company = questions.company_for(team)
    sections, numbers = [], {}
    for section in questions.sections_for(team):
        items = []
        for q in section['questions']:
            value = getattr(response, q['field'], None)
            chosen = value if isinstance(value, list) else [value]
            numbers[q['field']] = len(numbers) + 1  # numbered as shown, so an R&D-only form starts at 1
            if q['kind'] == questions.PARAMS:
                examples = {d['name']: d['example'] for d in q['defaults']}
                rows = q['defaults'] if value is None else [dict(row, example=examples.get(row['name'], '')) for row in value]
                items.append(dict(q, number=numbers[q['field']], title=q['title'].replace('{company}', company['name']), value=rows))
                continue
            if q['kind'] == questions.PEOPLE:
                value = value or [{}, {}]  # start with two blank rows
            items.append(dict(q, number=numbers[q['field']], placeholder=company.get('placeholders', {}).get(q['field'], q.get('placeholder', '')), title=q['title'].replace('{company}', company['name']), value=value or '', other=getattr(response, questions.other_field(q['field']), ''),
                              options=[dict(o, checked=o['key'] in chosen) for o in q['options']]))
        sections.append(dict(section, questions=items))
    return render(request, 'sharepoint/team_setup.html', {'save_url': reverse('sharepoint:setup_save', args=[team.slug]), 'sections': sections, 'saved': _saved(response), 'company': company, 'n': numbers, 'regions': questions.region_labels()})


@portal_required
@require_POST
def setup_save(request, team):
    """Save only the answers sent, so people filling in different questions do not overwrite each other."""
    try:
        answers = json.loads(request.body)['answers']
        if not isinstance(answers, dict) or not answers:
            raise ValueError('answers')
        shown = {q['field'] for s in questions.sections_for(team) for q in s['questions']}
        if not {name.removesuffix('_other') for name in answers} <= shown:
            raise ValueError('not on this form')
        cleaned = {name: questions.clean_value(name, value) for name, value in answers.items()}
    except (ValueError, KeyError, TypeError):
        return JsonResponse({'error': 'invalid answers'}, status=400)
    with transaction.atomic():
        TeamSetupResponse.objects.get_or_create(portal=team.slug)
        response = TeamSetupResponse.objects.select_for_update().get(portal=team.slug)
        columns = set()
        for name, value in cleaned.items():
            setattr(response, name, value)
            columns.add(name)
        response.updated_by = request.user.email
        response.save(update_fields=[*columns, 'updated_by', 'updated_at'])
    return JsonResponse({'saved': _saved(response)})


def home(request):
    if not request.user.is_authenticated:
        return redirect('sharepoint:login')
    if request.user.is_external:
        return redirect(_default_page(request.user))
    return render(request, 'sharepoint/choose.html', {'teams': [(t, questions.company_for(t)) for t in TeamPortal.objects.all()]})
