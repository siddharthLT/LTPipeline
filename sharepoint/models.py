from django.db import models


class TeamSetupResponse(models.Model):
    """A customer team's answers to the setup questionnaire: one shared row per portal. Questions live in sharepoint/questions.py."""
    portal = models.CharField(max_length=40, unique=True)

    fit_factors = models.JSONField('Q1', default=list, blank=True, help_text='What factors do you consider when evaluating whether a company is a good fit for Stevanato?')
    fit_factors_other = models.CharField('Q1 other', max_length=500, default='', blank=True)
    high_fit = models.JSONField('Q2', default=list, blank=True, help_text='What characteristics would make a company a HIGH-fit opportunity for Stevanato?')
    high_fit_other = models.CharField('Q2 other', max_length=500, default='', blank=True)
    medium_fit = models.JSONField('Q3', default=list, blank=True, help_text='What characteristics would make a company a MEDIUM-fit opportunity?')
    medium_fit_other = models.CharField('Q3 other', max_length=500, default='', blank=True)
    low_fit = models.JSONField('Q4', default=list, blank=True, help_text='What characteristics would make a company a LOW-fit or NOT-A-FIT opportunity?')
    low_fit_other = models.CharField('Q4 other', max_length=500, default='', blank=True)
    fit_method = models.CharField('Q5', max_length=40, default='', blank=True, help_text='How should a company\'s overall fit be determined?')
    fit_method_other = models.CharField('Q5 other', max_length=500, default='', blank=True)
    filters = models.JSONField('Q6', default=list, blank=True, help_text='Which of the following filters should we use to identify and qualify companies?')
    filters_other = models.CharField('Q6 other', max_length=500, default='', blank=True)
    filters_group_other = models.JSONField('Q6 other, by group', default=dict, blank=True, help_text='Text typed for "Other" under each filter group, e.g. {"modality": "..."}')
    divisions = models.JSONField('Q7', default=list, blank=True, help_text='Which Stevanato divisions should be considered when assessing company fit?')
    divisions_other = models.CharField('Q7 other', max_length=500, default='', blank=True)
    stakeholders = models.JSONField('Q8', default=list, blank=True, help_text='Which types of decision-makers or stakeholders does your team typically reach out to?')
    stakeholders_other = models.CharField('Q8 other', max_length=500, default='', blank=True)
    priority_stakeholders = models.JSONField('Q9', default=list, blank=True, help_text='Which stakeholders should be prioritized when identifying contacts at a target company?')
    priority_stakeholders_other = models.CharField('Q9 other', max_length=500, default='', blank=True)
    additional_inputs = models.TextField('Q10', default='', blank=True, help_text='Are there any specific companies, company types, criteria or scenarios that should be included or excluded from the targeting logic?')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.EmailField(blank=True, default='')

    def __str__(self):
        return '%s team setup' % self.portal
