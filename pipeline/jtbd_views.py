"""JTBD priority: which of the jobs to be done is asked for most, split into pipeline accounts and clients."""
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import Account, AccountRequirement, FeatureJTBD


def open_client_requirements():
    """[(account, [open requirements])] for clients (100% in the tracker) with at least one requirement not yet marked complete."""
    out = []
    for a in Account.objects.prefetch_related('stage_progress', 'requirements__jtbds'):
        if a.score < 100:
            continue
        reqs = [r for r in a.requirements.all() if not r.done]
        if reqs:
            out.append((a, reqs))
    out.sort(key=lambda r: (-len(r[1]), r[0].name.lower()))
    return out


def jtbd_demand():
    """One row per JTBD with the accounts that tied a requirement to it. A client is an account at 100% in the pipeline tracker;
    everything below that is pipeline. Demand counts accounts, not requirements, so one chatty account cannot tip the order."""
    accounts = {a.pk: a for a in Account.objects.prefetch_related('stage_progress')}
    rows = {j.pk: {'jtbd': j, 'pipeline': {}, 'clients': {}, 'reqs': 0} for j in FeatureJTBD.objects.all()}
    for r in AccountRequirement.objects.prefetch_related('jtbds').only('id', 'account_id'):
        acct = accounts.get(r.account_id)
        if not acct:
            continue
        group = 'clients' if acct.score >= 100 else 'pipeline'
        for j in r.jtbds.all():
            rows[j.pk][group][acct.pk] = acct
            rows[j.pk]['reqs'] += 1
    out = []
    for row in rows.values():
        row['pipeline'] = sorted(row['pipeline'].values(), key=lambda a: a.name.lower())
        row['clients'] = sorted(row['clients'].values(), key=lambda a: a.name.lower())
        row['p'], row['c'] = len(row['pipeline']), len(row['clients'])
        row['total'] = row['p'] + row['c']
        out.append(row)
    out.sort(key=lambda r: (-r['total'], -r['c'], r['jtbd'].number))
    top = max([r['total'] for r in out] + [1])
    for r in out:
        r['p_w'] = round(100 * r['p'] / top, 2)
        r['c_w'] = round(100 * r['c'] / top, 2)
    return out, top


@login_required
def jtbd_priority(request):
    rows, top = jtbd_demand()
    asked = [r for r in rows if r['total']]
    ctx = {'nav': 'jtbd', 'tab': 'jtbd', 'days': 30, 'rows': rows, 'top': top,
           'stats': {'jtbds': len(rows), 'asked': len(asked), 'unasked': len(rows) - len(asked),
                     'clients': sum(1 for a in Account.objects.prefetch_related('stage_progress') if a.score >= 100)}}
    return render(request, 'pipeline/jtbd_priority.html', ctx)
