"""Feature track: the product roadmap in the usage app. One page, five views of the same features."""
import datetime
import json

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import FeatureForm
from .models import Feature, FeatureGoal

PRIORITY_ORDER = {'high': 0, 'medium': 1, 'low': 2, '': 3}
# Among features that are not live, the ones closest to shipping come first; On Hold sinks.
STATUS_ORDER = {'partially_done': 0, 'under_development': 1, 'not_started': 2, 'on_hold': 3, 'live': 4}
STAGE_POINTS = {'queued': 0, 'in_progress': 1, 'in_review': 2, 'completed': 3}
# The board's columns, left to right; On Hold sits apart at the end.
BOARD = [('not_started', 'Not started'), ('under_development', 'Under Development'), ('partially_done', 'Partially Done'), ('live', 'Live'), ('on_hold', 'On Hold')]


def _as_dict(f):
    """What the dialog needs to fill itself in for editing."""
    out = {name: getattr(f, name) for name in FeatureForm.Meta.fields if name not in ('goals', 'jtbds', 'requested_by', 'owner', 'start_date', 'expected_release', 'actual_release', 'effort_days')}
    out.update(id=f.pk, goals=[g.pk for g in f.goals.all()], jtbds=[j.pk for j in f.jtbds.all()], requested_by=[a.pk for a in f.requested_by.all()], owner=f.owner_id or '', effort_days=str(f.effort_days) if f.effort_days is not None else '',
               reach=f.reach or '', score=f.score,
               **{d: getattr(f, d).isoformat() if getattr(f, d) else '' for d in ('start_date', 'expected_release', 'actual_release')})
    return out


def _share(counts, total):
    return [{'status': s, 'n': counts.get(s, 0), 'pct': round(100 * counts.get(s, 0) / total, 1)} for s, _ in BOARD if counts.get(s)]


def _breakdown(features, key):
    """For each value of `key` (a goal or an area): how many features are in each status, and the effort still open."""
    rows = {}
    for f in features:
        for k in key(f):
            r = rows.setdefault(k, {'name': k, 'counts': {}, 'n': 0, 'open_days': 0.0})
            r['counts'][f.status] = r['counts'].get(f.status, 0) + 1
            r['n'] += 1
            if f.status not in ('live', 'on_hold') and f.effort_days:
                r['open_days'] += float(f.effort_days)
    for r in rows.values():
        r['bars'] = _share(r['counts'], r['n'])
        r['live'] = round(100 * r['counts'].get('live', 0) / r['n'])
    return rows


def _map(features):
    """Effort against score for the features that can be scored, as percentages of the plot."""
    scored = [f for f in features if f.score is not None]
    xmax = max([float(f.effort_days) for f in scored] + [1])
    ymax = max([f.score for f in scored] + [1])
    dots = [{'f': f, 'x': round(4 + 90 * float(f.effort_days) / xmax, 1), 'y': round(4 + 90 * f.score / ymax, 1)} for f in scored]
    return {'dots': dots, 'xmax': xmax, 'ymax': ymax, 'unscored': len(features) - len(scored)}


def _timeline(features, today):
    """Bars from start to expected release (or actual release), on one shared date axis."""
    rows = []
    for f in features:
        start = f.start_date or f.expected_release or f.actual_release
        end = f.actual_release or f.expected_release or start
        if start:
            rows.append({'f': f, 'start': min(start, end), 'end': max(start, end)})
    if not rows:
        return {'rows': [], 'undated': len(features)}
    lo = min([r['start'] for r in rows] + [today]).replace(day=1)
    hi = max([r['end'] for r in rows] + [today]) + datetime.timedelta(days=14)
    span = max((hi - lo).days, 1)
    pct = lambda d: round(100 * (d - lo).days / span, 2)
    for r in rows:
        r['left'] = pct(r['start'])
        r['width'] = max(pct(r['end']) - r['left'], 1.2)
        r['late'] = bool(r['f'].expected_release and r['f'].expected_release < today and r['f'].status != 'live')
    months, d = [], lo
    while d <= hi:
        months.append({'label': d.strftime('%b %Y' if d.month == 1 or not months else '%b'), 'left': pct(d)})
        d = (d.replace(day=1) + datetime.timedelta(days=32)).replace(day=1)
    rows.sort(key=lambda r: (r['start'], r['f'].title.lower()))
    return {'rows': rows, 'months': months, 'today': pct(today), 'undated': len(features) - len(rows)}


def sort_key(f):
    """Live features go last, however high their priority. The rest run by priority, then goals, then score,
    then status, then how far design / dev / QA have got, then title. Goals: ones serving a goal come before ones
    that serve none, lowest goal code first. Score and stage progress: higher first, unscored last."""
    codes = sorted(g.code for g in f.goals.all())
    stages = sum(STAGE_POINTS[s] for s in (f.design_status, f.dev_status, f.qa_status))
    return (f.status == 'live', PRIORITY_ORDER[f.priority], not codes, codes[0] if codes else '',
            f.score is None, -(f.score or 0), STATUS_ORDER[f.status], -stages, f.title.lower())


def _page(request, form=None, editing=None):
    today = datetime.date.today()
    features = list(Feature.objects.select_related('owner').prefetch_related('goals', 'jtbds', 'requested_by'))
    features.sort(key=sort_key)
    for f in features:
        f.goal_list = list(f.goals.all())
        f.goal_ids = ','.join(str(g.pk) for g in f.goal_list)
        f.jtbd_list = list(f.jtbds.all())
        f.account_list = sorted(f.requested_by.all(), key=lambda a: a.name.lower())
        f.search_text = ' '.join([f.title, f.area, f.owner.email if f.owner else '', f.details, f.problem,
                                  *(j.name for j in f.jtbd_list), *(a.name for a in f.account_list)]).lower()
    counts = {}
    for f in features:
        counts[f.status] = counts.get(f.status, 0) + 1
    goals = list(FeatureGoal.objects.all())
    by_goal = _breakdown(features, lambda f: [str(g) for g in f.goal_list] or ['No goal yet'])
    by_area = _breakdown(features, lambda f: [f.area])
    ctx = {
        'nav': 'features', 'tab': 'features', 'days': 30, 'features': features, 'goals': goals,
        'board': [{'status': s, 'label': label, 'items': [f for f in features if f.status == s]} for s, label in BOARD],
        'stats': {'total': len(features), 'live': counts.get('live', 0), 'building': counts.get('under_development', 0) + counts.get('partially_done', 0),
                  'hold': counts.get('on_hold', 0), 'not_started': counts.get('not_started', 0),
                  'open_days': sum(float(f.effort_days or 0) for f in features if f.status not in ('live', 'on_hold')),
                  'blocked': sum(1 for f in features if f.blocked and f.status != 'live')},
        'by_goal': sorted(by_goal.values(), key=lambda r: (r['name'] == 'No goal yet', r['name'])),
        'by_area': sorted(by_area.values(), key=lambda r: (-r['n'], r['name'])),
        'map': _map(features), 'timeline': _timeline(features, today),
        'areas': sorted({f.area for f in features}, key=str.lower),
        'owners': sorted({f.owner for f in features if f.owner}, key=lambda u: u.email),
        'statuses': Feature.STATUSES, 'priorities': Feature.PRIORITIES, 'status_labels': dict(Feature.STATUSES),
        'form': form or FeatureForm(), 'show_form': form is not None, 'editing': editing,
        'features_json': {str(f.pk): _as_dict(f) for f in features},
    }
    return render(request, 'pipeline/features.html', ctx)


@login_required
def features(request):
    return _page(request)


@login_required
@require_POST
def feature_save(request):
    instance = Feature.objects.filter(pk=request.POST.get('id') or None).first()
    form = FeatureForm(request.POST, instance=instance)
    if not form.is_valid():
        return _page(request, form=form, editing=instance)
    form.save()
    return redirect('pipeline:features')


@login_required
@require_POST
def feature_delete(request, pk):
    get_object_or_404(Feature, pk=pk).delete()
    return redirect('pipeline:features')
