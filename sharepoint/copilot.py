"""The team setup as a guided conversation. A second front end over the same questions, the same shared row and the
same save endpoint as the form in views.py. Nothing links here: it is reached by its address only."""
from django.shortcuts import render

from . import questions
from .decorators import portal_required
from .models import TeamSetupResponse
from .views import _saved


@portal_required('stevanato')
def stevanato_copilot(request):
    response = TeamSetupResponse.objects.filter(portal='stevanato').first()
    company = questions.PORTALS['stevanato']
    sections = []
    for section in questions.SECTIONS:
        items = []
        for q in section['questions']:
            value = getattr(response, q['field'], None)
            chosen = value if isinstance(value, list) else [value]
            if q['kind'] == questions.PEOPLE:
                value = value or [{}]
            items.append(dict(q, title=q['title'].replace('{company}', company['name']), value=value or '',
                              other=getattr(response, questions.other_field(q['field']), ''),
                              options=[dict(o, checked=o['key'] in chosen) for o in q['options']]))
        sections.append(dict(section, questions=items))
    return render(request, 'sharepoint/copilot.html', {'sections': sections, 'saved': _saved(response), 'company': company, 'regions': questions.region_labels()})
