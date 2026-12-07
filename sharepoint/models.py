from django.db import models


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

    fit_factors = models.JSONField('Q9', default=list, blank=True, help_text='What factors do you consider when evaluating whether a company is a good fit for Stevanato?')
    fit_factors_other = models.CharField('Q9 other', max_length=500, default='', blank=True)
    high_fit = models.JSONField('Q10', default=list, blank=True, help_text='What characteristics would make a company a HIGH-fit opportunity for Stevanato?')
    high_fit_other = models.CharField('Q10 other', max_length=500, default='', blank=True)
    medium_fit = models.JSONField('Q11', default=list, blank=True, help_text='What characteristics would make a company a MEDIUM-fit opportunity?')
    medium_fit_other = models.CharField('Q11 other', max_length=500, default='', blank=True)
    low_fit = models.JSONField('Q12', default=list, blank=True, help_text='What characteristics would make a company a LOW-fit or NOT-A-FIT opportunity?')
    low_fit_other = models.CharField('Q12 other', max_length=500, default='', blank=True)
    fit_method = models.CharField('Q13', max_length=40, default='', blank=True, help_text='How should a company\'s overall fit be determined?')
    fit_method_other = models.CharField('Q13 other', max_length=500, default='', blank=True)
    stakeholders = models.JSONField('Q14', default=list, blank=True, help_text='Which types of decision-makers or stakeholders does your team typically reach out to?')
    stakeholders_other = models.CharField('Q14 other', max_length=500, default='', blank=True)
    priority_stakeholders = models.JSONField('Q15', default=list, blank=True, help_text='Which stakeholders should be prioritized when identifying contacts at a target company?')
    priority_stakeholders_other = models.CharField('Q15 other', max_length=500, default='', blank=True)
    additional_inputs = models.TextField('Q16', default='', blank=True, help_text='Are there any specific companies, company types, criteria or scenarios that should be included or excluded from the targeting logic?')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.EmailField(blank=True, default='')

    def __str__(self):
        return '%s team setup' % self.portal
