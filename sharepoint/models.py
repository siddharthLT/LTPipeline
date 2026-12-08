from django.db import models


class TeamPortal(models.Model):
    """A customer company with a setup form. Created from the pipeline app; its form is at /<slug>-lunartree-setup."""
    slug = models.SlugField(max_length=40, unique=True)  # also what User.portal and TeamSetupResponse.portal hold
    name = models.CharField(max_length=200)
    email_domain = models.CharField(max_length=200, blank=True, default='')
    logo_url = models.URLField(max_length=500, blank=True, default='')
    bd_enabled = models.BooleanField(default=True)
    rd_enabled = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    @property
    def path(self):
        return '/%s-lunartree-setup' % self.slug


class TeamSetupResponse(models.Model):
    """A customer team's answers to the setup questionnaire: one shared row per portal. Questions live in sharepoint/questions.py."""
    portal = models.CharField(max_length=40, unique=True)

    # Understanding your business: free text, up to 1,000 characters each (the form enforces and counts it).
    business_overview = models.TextField('Q1', default='', blank=True, help_text='What does the company do?')
    services_revenue = models.TextField('Q2', default='', blank=True, help_text='What are the services you provide and your revenue model?')
    differentiators = models.TextField('Q3', default='', blank=True, help_text='What sets you apart from your competitors?')

    org_types = models.JSONField('Q4', default=list, blank=True, help_text='What kind of organisations do you sell to?')
    org_types_other = models.CharField('Q4 other', max_length=500, default='', blank=True)
    clinical_stages = models.JSONField('Q5', default=list, blank=True, help_text='Which clinical stages do you target?')
    clinical_stages_other = models.CharField('Q5 other', max_length=500, default='', blank=True)
    modalities = models.JSONField('Q6', default=list, blank=True, help_text='Which modalities do you work with?')
    modalities_other = models.CharField('Q6 other', max_length=500, default='', blank=True)

    therapeutic_areas = models.JSONField('Q7', default=list, blank=True, help_text='Which therapeutic areas do you focus on?')
    therapeutic_areas_other = models.CharField('Q7 other', max_length=500, default='', blank=True)
    funding_stages = models.JSONField('Q8', default=list, blank=True, help_text='Which funding stages can pay for your services?')
    funding_stages_other = models.CharField('Q8 other', max_length=500, default='', blank=True)

    high_opportunity = models.TextField('Q9', default='', blank=True, help_text='What characteristics would make a company a HIGH-fit opportunity?')
    medium_opportunity = models.TextField('Q10', default='', blank=True, help_text='What characteristics would make a company a MEDIUM-fit opportunity?')
    low_opportunity = models.TextField('Q11', default='', blank=True, help_text='What characteristics would make a company a LOW-fit opportunity?')
    geographies = models.JSONField('Q12', default=list, blank=True, help_text='Which geographies do you target?')
    geographies_other = models.CharField('Q12 other', max_length=500, default='', blank=True)
    territories = models.TextField('Q13', default='', blank=True, help_text='Within those, do you target any specific countries, states or regions?')
    bd_team = models.JSONField('Q14', default=list, blank=True, help_text='Which BD person handles which territory? A list of {name, email, territory, digest}.')
    stakeholders = models.JSONField('Q15', default=list, blank=True, help_text='Which decision makers does your team typically reach out to?')
    stakeholders_other = models.CharField('Q15 other', max_length=500, default='', blank=True)
    drug_programs = models.JSONField('Q16', default=list, blank=True, help_text='What kind of drug programs should we track?')
    drug_programs_other = models.CharField('Q16 other', max_length=500, default='', blank=True)
    watchlist = models.TextField('Q17', default='', blank=True, help_text='Keywords, accounts or organizations to track in watchlist emails.')
    additional_inputs = models.TextField('Q18', default='', blank=True, help_text='Are there any specific companies, company types, criteria or scenarios that should be included or excluded from the targeting logic?')

    # R&D setup: only asked of teams with R&D switched on.
    rd_platform = models.TextField('Q19', default='', blank=True, help_text='What can you make, at what scale, and what are your limits?')
    rd_criteria = models.TextField('Q20', default='', blank=True, help_text='Which kinds of molecules should we find and assess?')
    rd_priorities = models.TextField('Q21', default='', blank=True, help_text='What should weigh most, and when should a molecule always score low?')
    rd_profile_fields = models.JSONField('Q22', default=list, blank=True, help_text='Which molecule profile fields should we capture?')
    rd_extra_fields = models.TextField('Q23', default='', blank=True, help_text='Any extra fields?')
    # A list of {name, text}. Empty (null) means never answered, so the form offers the standard parameters; [] means all were removed.
    rd_high = models.JSONField('Q24', null=True, blank=True, help_text='HIGH priority molecule, by parameter.')
    rd_medium = models.JSONField('Q25', null=True, blank=True, help_text='MEDIUM priority molecule, by parameter.')
    rd_low = models.JSONField('Q26', null=True, blank=True, help_text='LOW priority molecule, by parameter.')
    rd_action_teams = models.JSONField('Q27', default=list, blank=True, help_text='Which teams should get actions?')
    rd_action_teams_other = models.CharField('Q27 other', max_length=500, default='', blank=True)
    rd_bd_checks = models.JSONField('Q28', default=list, blank=True, help_text='What should BDs find out before reaching out?')
    rd_bd_checks_other = models.CharField('Q28 other', max_length=500, default='', blank=True)
    rd_tech_checks = models.JSONField('Q29', default=list, blank=True, help_text='What should technical and regulatory teams check?')
    rd_tech_checks_other = models.CharField('Q29 other', max_length=500, default='', blank=True)
    rd_sources = models.JSONField('Q30', default=list, blank=True, help_text='Where should actions point people to look?')
    rd_sources_other = models.CharField('Q30 other', max_length=500, default='', blank=True)
    rd_always_check = models.TextField('Q31', default='', blank=True, help_text='Anything the team always checks?')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.EmailField(blank=True, default='')

    def __str__(self):
        return '%s team setup' % self.portal
