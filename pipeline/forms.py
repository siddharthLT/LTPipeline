import re

from django import forms

from accounts.models import User
from .models import MEETING_PARTS, Account, AccountRequirement, Feature, FeatureGoal, FeatureJTBD, MeetingNote, SentEmail, Task, TimelineEvent, UsageStage, normalize_domain
from .stages import CRITERIA

DOMAIN_RE = re.compile(r'^(?=.{1,253}$)([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$')


class StyledMixin:
    """Apply design-system classes to every widget."""

    def _style(self):
        for field in self.fields.values():
            w = field.widget
            if isinstance(w, forms.CheckboxInput):
                continue
            if isinstance(w, forms.Textarea):
                w.attrs.setdefault('rows', 4)
                w.attrs['class'] = 'textarea'
            else:
                w.attrs['class'] = 'field__input field__input--plain'
            if isinstance(w, forms.Select):
                w.attrs['class'] += ' field__select'


class StyledModelForm(StyledMixin, forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style()


class AccountForm(forms.ModelForm):
    """Used by the Add Account dialog (inputs are rendered by hand)."""

    class Meta:
        model = Account
        fields = ['name', 'domain']

    def clean_name(self):
        return self.cleaned_data['name'].strip()

    def clean_domain(self):
        domain = normalize_domain(self.cleaned_data['domain'])
        if not DOMAIN_RE.match(domain):
            raise forms.ValidationError('Enter a valid domain, e.g. acmebio.com')
        if Account.objects.filter(domain=domain).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('This company is already in the pipeline.')
        return domain


class CompanyForm(StyledMixin, AccountForm):
    class Meta(AccountForm.Meta):
        fields = ['name', 'domain', 'segment', 'deal_value', 'sales_marketing_team', 'advisors']
        labels = {'segment': 'Segment', 'name': 'Company name', 'domain': 'Company domain URL', 'deal_value': 'Deal value',
                  'sales_marketing_team': 'Sales and marketing team size', 'advisors': 'Advisors who connect us'}
        widgets = {'deal_value': forms.TextInput(attrs={'placeholder': '$15K'}),
                   'advisors': forms.TextInput(attrs={'placeholder': 'Mak, PK'})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style()


class OverviewForm(StyledModelForm):
    class Meta:
        model = Account
        fields = ['what_they_do', 'what_they_service', 'who_they_service']
        labels = {'what_they_do': 'What they do', 'what_they_service': 'What they service', 'who_they_service': 'Who they service'}
        widgets = {f: forms.Textarea(attrs={'rows': 4}) for f in fields}


class ProfileForm(StyledModelForm):
    class Meta:
        model = Account
        fields = ['modality', 'therapeutic_focus', 'trial_phase', 'geography']
        labels = {'modality': 'Modality', 'therapeutic_focus': 'Therapeutic focus', 'trial_phase': 'Trial phase', 'geography': 'Geography'}
        widgets = {f: forms.Textarea(attrs={'rows': 3}) for f in fields}


class IcpForm(StyledModelForm):
    class Meta:
        model = Account
        fields = ['icp', 'icp_source']
        labels = {'icp': 'Their ICP', 'icp_source': 'Source'}
        widgets = {'icp': forms.Textarea(attrs={'rows': 8, 'placeholder': 'One point per line'})}
        help_texts = {'icp': 'One point per line.'}


class DateInput(forms.DateInput):
    input_type = 'date'

    def __init__(self, **kw):
        super().__init__(format='%Y-%m-%d', **kw)


class StageEditForm(StyledMixin, forms.Form):
    """One step: tick the criteria that are met. The step is done when every criterion is met."""

    def __init__(self, account, num, *args, **kwargs):
        self.progress = account.stage_progress.get(stage=num)
        super().__init__(*args, **kwargs)
        met = set(self.progress.criteria)
        for key, label in CRITERIA[num]:
            self.fields[f'c_{key}'] = forms.BooleanField(required=False, initial=key in met, label=label)
        self.fields['why'] = forms.CharField(
            required=False, initial=self.progress.why, label='Evidence',
            widget=forms.Textarea(attrs={'rows': 4, 'placeholder': 'What shows these criteria are met, or what is missing'}))
        self.fields['target_date'] = forms.DateField(
            required=False, initial=self.progress.target_date, label='Target date (optional)', widget=DateInput())
        self.num = num
        self.intro = f'Done when all {len(CRITERIA[num])} criteria are met. A target date replaces the predicted date and moves the steps after it.'
        self._style()

    def save(self):
        p = self.progress
        p.criteria = [k for k, _ in CRITERIA[self.num] if self.cleaned_data[f'c_{k}']]
        p.done = len(p.criteria) == len(CRITERIA[self.num])
        p.why = self.cleaned_data['why'].strip()
        p.target_date = self.cleaned_data['target_date']
        p.save(update_fields=['criteria', 'done', 'why', 'target_date'])
        return p


class MeetingForm(StyledModelForm):
    class Meta:
        model = MeetingNote
        fields = ['title', 'held_on']
        labels = {'title': 'Meeting', 'held_on': 'Date'}
        widgets = {'title': forms.TextInput(attrs={'placeholder': 'Sep 21 product walkthrough'}), 'held_on': DateInput()}


def meeting_part_form(part):
    label = dict(MEETING_PARTS)[part]

    class MeetingPartForm(StyledModelForm):
        class Meta:
            model = MeetingNote
            fields = [part]
            labels = {part: label}
            widgets = {part: forms.Textarea(attrs={'rows': 8, 'placeholder': 'One point per line'})}
            help_texts = {part: 'One point per line.'}

    return MeetingPartForm


class EventForm(StyledModelForm):
    class Meta:
        model = TimelineEvent
        fields = ['date', 'kind', 'text']
        labels = {'date': 'Date', 'kind': 'Type', 'text': 'What happened'}
        widgets = {'date': DateInput(), 'text': forms.Textarea(attrs={'rows': 3})}


class EmailForm(StyledModelForm):
    class Meta:
        model = SentEmail
        fields = ['sent_on', 'subject', 'recipients', 'body']
        labels = {'sent_on': 'Date sent', 'subject': 'Subject', 'recipients': 'To / cc', 'body': 'Email'}
        widgets = {'sent_on': DateInput(), 'body': forms.Textarea(attrs={'rows': 10})}


class ActionForm(StyledModelForm):
    class Meta:
        model = Task
        fields = ['title', 'owner', 'due_date']
        labels = {'title': 'What needs to happen', 'owner': 'Owner', 'due_date': 'Date'}
        widgets = {'title': forms.TextInput(attrs={'placeholder': 'Send Andrea the rerun mAb workspace'}),
                   'owner': forms.TextInput(attrs={'placeholder': 'Siddharth'}), 'due_date': DateInput()}


class RequirementForm(StyledModelForm):
    """One ask belongs to one job. Saving it also puts the ask in the account's actions."""
    job = forms.ModelChoiceField(FeatureJTBD.objects.all(), label='Job it belongs to', empty_label='Choose a job')

    class Meta:
        model = AccountRequirement
        fields = ['requirement']
        labels = {'requirement': 'Ask'}
        widgets = {'requirement': forms.Textarea(attrs={'rows': 3, 'placeholder': 'What they asked for, in their words'})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.order_fields(['job', 'requirement'])
        if self.instance.pk and not self.initial.get('job'):
            first = self.instance.jtbds.order_by('number').first()
            self.initial['job'] = first.pk if first else None

    def save(self, commit=True):
        is_new = self.instance.pk is None
        req = super().save(commit)
        if commit:
            req.jtbds.set([self.cleaned_data['job']])
            if is_new or req.task_id:  # an ask kept apart from an existing action stays apart
                req.sync_task()
        return req


# --- Deal snapshot, short thesis, commercial path: small forms built from a field spec ---
def section_form(spec, intro=''):
    """spec: (field, label, kind, hint). kind is text | area | bullets | date | check."""
    labels = {f: label for f, label, *_ in spec}
    widgets, help_texts = {}, {}
    for f, _, kind, *rest in spec:
        hint = rest[0] if rest else ''
        if kind == 'area':
            widgets[f] = forms.Textarea(attrs={'rows': 4, 'placeholder': hint})
        elif kind == 'bullets':
            widgets[f] = forms.Textarea(attrs={'rows': 5, 'placeholder': 'One point per line'})
            help_texts[f] = hint or 'One point per line.'
        elif kind == 'date':
            widgets[f] = DateInput()
        elif kind == 'text':
            widgets[f] = forms.TextInput(attrs={'placeholder': hint})
        elif kind == 'check' and hint:
            help_texts[f] = hint
    meta = type('Meta', (), {'model': Account, 'fields': [f for f, *_ in spec],
                             'labels': labels, 'widgets': widgets, 'help_texts': help_texts})
    return type('SectionForm', (StyledModelForm,), {'Meta': meta, 'intro': intro})


SNAPSHOT_FORMS = {
    'people': (section_form([
        ('buyer', 'Buyer: who signs and holds the budget', 'bullets'),
        ('champion', 'Champion', 'bullets'),
        ('users', 'Users: who will be in the product', 'bullets'),
        ('blockers', 'Blockers: who or what can stop it', 'bullets'),
        ('who_cares', 'Who actually cares, and why', 'area', 'The person and the reason they care'),
    ]), 'Who decides, who uses it, who can block it', 'people'),
    'move': (section_form([
        ('must_happen', 'What has to happen for the deal to move', 'bullets'),
        ('biggest_risk', 'Biggest current risk', 'area', 'The main reason this may not happen'),
    ]), 'What has to happen, and the biggest risk', 'move'),
    'usage': (section_form([
        ('usage_tried', 'At least 1 user tried the product', 'check'),
        ('usage_value', 'At least 1 user reached value (decision makers enriched, email written, or copilot used)', 'check'),
        ('usage_onboarded', '100% of invited users onboarded', 'check'),
        ('integration_started', 'Integration or expansion started', 'check'),
    ]), 'Usage and path', 'path'),
    'why': (section_form([
        ('why_buy', 'Why would this company buy BioLens? Their biggest problem', 'area'),
        ('pain_now', 'What problem is painful enough right now', 'area'),
    ]), 'Why would they buy?', 'thesis-why'),
    'first': (section_form([
        ('buying_first', 'What are they buying first? The specific workflow, not "the platform"', 'area'),
    ]), 'What are they buying first?', 'thesis-first'),
    'before': (section_form([
        ('before_pay', 'What has to happen before they pay', 'bullets', 'Demo, data quality, usage, security, procurement, integration, internal sponsor. One per line.'),
    ]), 'What has to happen before they pay?', 'thesis-before'),
    'expand': (section_form([
        ('expand_when', 'What would make them expand', 'bullets', 'More users, more credits, another workflow, CRM integration, business unit. One per line.'),
        ('expansion_trigger', 'The expansion trigger in one line', 'text', 'Salesforce integration'),
    ]), 'What would make them expand?', 'thesis-expand'),
    'commercial': (section_form([
        ('trial_note', 'Trial or usage terms', 'text', '14 day trial'),
        ('expected_credits', 'Expected usage', 'text', '500 credits a month'),
        ('pilot_value', 'Pilot value', 'text', '$20K'),
        ('pilot_date', 'Pilot date (leave empty to use the predicted date)', 'date'),
        ('annual_value', 'Annual value', 'text', '$75K'),
        ('annual_date', 'Annual decision date (leave empty to use the predicted date)', 'date'),
    ]), 'Realistic commercial path', 'thesis-path'),
    'whynot': (section_form([
        ('why_not', 'Why might they not buy', 'bullets', 'Existing tools, weak usage, no budget, wrong buyer, internal build, procurement, no urgency. One per line.'),
    ]), 'Why might they not buy?', 'thesis-whynot'),
    # Pilot answers. Questions 4 to 8 edit fields that already exist elsewhere, so an answer is only ever kept in one place.
    'pilot_a': (section_form([
        ('pilot_point_a', 'What does point A look like?', 'area', 'Where they are today: the people, tools and effort the job takes now'),
    ]), 'Point A', 'pilot-q1'),
    'pilot_b': (section_form([
        ('pilot_point_b', 'What does point B look like?', 'area', 'Where the pilot should get them'),
    ]), 'Point B', 'pilot-q2'),
    'pilot_metric': (section_form([
        ('pilot_metric', 'Which metric should change?', 'area', 'The one number that shows the pilot worked, with how it is measured'),
    ]), 'The metric that should change', 'pilot-q3'),
    'pilot_work': (section_form([
        ('buying_first', 'What work will BioLens take on? The specific workflow, not "the platform"', 'area'),
    ]), 'The work BioLens takes on', 'pilot-q4'),
    'pilot_credits': (section_form([
        ('expected_credits', 'How will credits be consumed?', 'text', 'Modelled at the agreed universe size, 500 credits a month'),
    ]), 'How credits will be consumed', 'pilot-q5'),
    'pilot_when': (section_form([
        ('annual_date', 'When is the production decision?', 'date'),
    ]), 'The production decision date', 'pilot-q6'),
    'pilot_cost': (section_form([
        ('annual_value', 'What does production cost if it works?', 'text', '$75K'),
    ]), 'What production costs', 'pilot-q7'),
    'pilot_who': (section_form([
        ('buyer', 'Which senior person makes that decision? Who signs and holds the budget', 'bullets'),
    ]), 'Who makes the decision', 'pilot-q8'),
}


class UsageStageForm(StyledModelForm):
    class Meta:
        model = UsageStage
        fields = ['name', 'window', 'healthy', 'credits', 'moves_on', 'gate']
        labels = {'name': 'Stage', 'window': 'When', 'healthy': 'What healthy usage looks like',
                  'credits': 'Credit use to expect', 'moves_on': 'What justifies moving to the next stage',
                  'gate': 'Where to gate or guide in the product'}
        widgets = {
            'healthy': forms.Textarea(attrs={'rows': 6, 'placeholder': 'One point per line'}),
            'credits': forms.Textarea(attrs={'rows': 2}),
            'moves_on': forms.Textarea(attrs={'rows': 3}),
            'gate': forms.Textarea(attrs={'rows': 6, 'placeholder': 'One point per line'}),
        }
        help_texts = {'healthy': 'One point per line.', 'gate': 'One point per line. Start a line with Guide: or Gate: to label it.'}


class FeatureForm(StyledModelForm):
    """The Add / Edit feature dialog. Feature, area, priority and status are required; everything else can be filled in as it is known."""

    class Meta:
        model = Feature
        fields = ['jtbds', 'requested_by', 'title', 'area', 'priority', 'goals', 'effort_days', 'status', 'problem', 'details', 'metrics', 'source', 'owner',
                  'start_date', 'expected_release', 'dependencies', 'risks', 'design_status', 'dev_status', 'qa_status', 'blocked',
                  'blocker_notes', 'reach', 'impact', 'confidence', 'actual_release', 'review_status', 'impact_assessment',
                  'communicated', 'iteration_needed', 'next_steps']
        widgets = {
            'goals': forms.CheckboxSelectMultiple, 'jtbds': forms.CheckboxSelectMultiple, 'requested_by': forms.CheckboxSelectMultiple,
            'start_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'expected_release': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'actual_release': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'effort_days': forms.NumberInput(attrs={'step': '0.25', 'min': '0', 'inputmode': 'decimal'}),
            'problem': forms.Textarea(attrs={'rows': 3}), 'details': forms.Textarea(attrs={'rows': 3}),
            'metrics': forms.Textarea(attrs={'rows': 3}), 'dependencies': forms.Textarea(attrs={'rows': 2}),
            'risks': forms.Textarea(attrs={'rows': 2}), 'blocker_notes': forms.Textarea(attrs={'rows': 2}),
            'impact_assessment': forms.Textarea(attrs={'rows': 3}), 'next_steps': forms.Textarea(attrs={'rows': 2}),
        }

    NEW_AREA = '__new__'
    area = forms.ChoiceField(label='Area')
    new_area = forms.CharField(label='New area name', max_length=120, required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Areas are whatever the features already use; Add new area, last, is the only way to make another.
        areas = sorted(set(Feature.objects.exclude(area='').values_list('area', flat=True)), key=str.lower)
        self.fields['area'].choices = [('', 'Choose…')] + [(a, a) for a in areas] + [(self.NEW_AREA, 'Add new area…')]
        self.fields['area'].widget.attrs.pop('list', None)
        self.fields['goals'].widget.attrs.pop('class', None)
        self.fields['goals'].queryset = FeatureGoal.objects.all()
        for name, qs in (('jtbds', FeatureJTBD.objects.all()), ('requested_by', Account.objects.order_by('name'))):
            self.fields[name].widget.attrs.pop('class', None)
            self.fields[name].queryset = qs
        for name in ('priority', 'impact', 'confidence', 'source', 'review_status', 'reach'):
            self.fields[name].choices = [('', 'Choose…')] + [c for c in self.fields[name].choices if c[0] != '']
        self.fields['priority'].required = True
        self.fields['owner'].queryset = User.objects.filter(is_active=True, portal='').order_by('email')
        self.fields['owner'].label_from_instance = lambda u: u.name or u.email
        self.fields['owner'].empty_label = 'Nobody yet'
        self.fields['effort_days'].min_value = 0
        self.fields['new_area'].widget.attrs.update(autocomplete='off')

    def clean_title(self):
        return ' '.join(self.cleaned_data['title'].split())

    def clean_new_area(self):
        return ' '.join(self.cleaned_data['new_area'].split())

    def clean_effort_days(self):
        value = self.cleaned_data['effort_days']
        if value is not None and value < 0:
            raise forms.ValidationError('Effort cannot be negative.')
        return value

    def clean(self):
        data = super().clean()
        if data.get('area') == self.NEW_AREA:
            name = data.get('new_area', '')
            if not name:
                self.add_error('new_area', 'Type the new area name.')
            else:
                known = {v.lower(): v for v, _ in self.fields['area'].choices if v and v != self.NEW_AREA}
                data['area'] = known.get(name.lower(), name)
        start, due = data.get('start_date'), data.get('expected_release')
        if start and due and due < start:
            self.add_error('expected_release', 'The release date is before the start date.')
        if not data.get('blocked'):
            data['blocker_notes'] = ''
        return data
