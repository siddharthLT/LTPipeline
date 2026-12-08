"""Generate team setup: which companies have a setup form on the customer portal, and who at each may open it."""
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.text import slugify
from django.views.decorators.http import require_POST

from accounts.models import User
from sharepoint import questions
from sharepoint.models import TeamPortal

from .models import Account, normalize_domain


def _slug(account):
    return slugify(account.name)[:40].strip('-')


@login_required
def team_setups(request):
    teams = list(TeamPortal.objects.all())
    users = {}
    for u in User.objects.filter(is_active=True, portal__in=[t.slug for t in teams]).order_by('email'):
        users.setdefault(u.portal, []).append(u)
    slugs, domains = {t.slug for t in teams}, {t.email_domain for t in teams if t.email_domain}
    return render(request, 'pipeline/team_setups.html', {
        'nav': 'team_setups', 'rows': [(t, users.get(t.slug, []), settings.SHAREPOINT_URL + t.path) for t in teams],
        'available': [a for a in Account.objects.order_by('name') if _slug(a) and _slug(a) not in slugs and normalize_domain(a.domain) not in domains],
        'rd_ready': questions.has_rd_questions(),
    })


@login_required
@require_POST
def team_setup_create(request):
    pk = request.POST.get('account', '')
    account = get_object_or_404(Account, pk=pk if pk.isdigit() else 0)
    team, created = TeamPortal.objects.get_or_create(slug=_slug(account), defaults={
        'name': account.name, 'email_domain': normalize_domain(account.domain), 'logo_url': account.logo_url})
    messages.success(request, ('Team setup generated for %s.' if created else '%s already has a team setup.') % team.name)
    return redirect('pipeline:team_setups')


@login_required
@require_POST
def team_setup_toggle(request, slug, track):
    team = get_object_or_404(TeamPortal, slug=slug)
    if track == 'bd' or (track == 'rd' and questions.has_rd_questions()):
        setattr(team, track + '_enabled', request.POST.get('on') == '1')
        team.save(update_fields=[track + '_enabled'])
    return redirect('pipeline:team_setups')


@login_required
@require_POST
def team_user_add(request, slug):
    team = get_object_or_404(TeamPortal, slug=slug)
    email, name = request.POST.get('email', '').strip().lower(), request.POST.get('name', '').strip()[:150]
    try:
        validate_email(email)
    except ValidationError:
        messages.error(request, 'Enter a valid email address.')
        return redirect('pipeline:team_setups')
    user = User.objects.filter(email__iexact=email).first()
    if email.endswith('@lunartree.bio') or (user and not user.portal):
        messages.error(request, '%s is a Lunartree login and can already open every team setup.' % email)
    elif user and user.is_active and user.portal != team.slug:
        messages.error(request, '%s already has access to another team setup (%s).' % (email, user.portal))
    elif user:
        user.portal, user.is_active, user.name = team.slug, True, name or user.name
        user.save(update_fields=['portal', 'is_active', 'name'])
        messages.success(request, '%s can now open the %s setup.' % (email, team.name))
    else:
        User.objects.create_user(email, None, name=name, portal=team.slug)  # no password: the emailed code is the only way in
        messages.success(request, '%s can now open the %s setup.' % (email, team.name))
    return redirect('pipeline:team_setups')


@login_required
@require_POST
def team_user_remove(request, slug, user_id):
    user = get_object_or_404(User, pk=user_id, portal=slug)
    user.is_active = False
    user.save(update_fields=['is_active'])
    messages.success(request, '%s no longer has access.' % user.email)
    return redirect('pipeline:team_setups')
