from django.db import migrations, models

# The jobs to be done BioLens addresses, from the JTBD sheet.
JTBDS = [(1, 'Find new leads that fit my territory'),
    (2, 'Find more companies like the ones already working for me'),
    (3, 'Find biotechs before they go public or RFP'),
    (4, "Get key signals of what's happening at key accounts"),
    (5, 'Morning briefing - what needs my attention today'),
    (6, 'Prep for a conference, regional visit - who to meet and why'),
    (7, 'Evaluate a molecule for BD or R&D fit'),
    (8, 'Support an active RFP or deal in motion'),
    (9, 'Prioritise accounts to focus on this week'),
    (10, 'Find the right person to contact'),
    (11, 'Write personalised first-touch outreach'),
    (12, 'Prep for a BD call'),
    (13, 'Follow up after a conference'),
    (14, 'Justify a BD decision to leadership'),
    (15, 'Onboard a new BD rep onto a territory fast'),
    (16, 'Identify open CDMO opportunities in clinical trials'),
    (17, 'Find NIH grants as early signals for programs before trials'),
    (18, 'Give leadership a market overview'),
    (19, 'Scan conference abstracts for emerging labs'),
    (20, 'Keep CRM updated without doing it manually'),
    (21, 'Plan capacity around upcoming demand'),
    (22, 'Run competitive intelligence'),
    (23, 'Search internal knowledge + external data together'),
    (24, "Understand why we're losing deals"),
    (25, 'Find warm paths through alumni'),
    (26, 'Know who owns an account internally'),
    (27, "Track what's been done on an account"),
    (28, 'Prevent two reps pursuing the same account from different angles')]


def seed(apps, schema_editor):
    JTBD = apps.get_model('pipeline', 'FeatureJTBD')
    for number, name in JTBDS:
        JTBD.objects.get_or_create(number=number, defaults={'name': name})


class Migration(migrations.Migration):

    dependencies = [('pipeline', '0021_posthog_snapshot')]

    operations = [
        migrations.CreateModel(
            name='FeatureJTBD',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('number', models.PositiveSmallIntegerField(unique=True)),
                ('name', models.CharField(max_length=200)),
            ],
            options={'verbose_name': 'JTBD', 'ordering': ['number']},
        ),
        migrations.AddField(
            model_name='feature',
            name='jtbds',
            field=models.ManyToManyField(blank=True, related_name='features', to='pipeline.featurejtbd', verbose_name='JTBD'),
        ),
        migrations.AddField(
            model_name='feature',
            name='requested_by',
            field=models.ManyToManyField(blank=True, related_name='requested_features', to='pipeline.account', verbose_name='Requirement from'),
        ),
        migrations.RunPython(seed, migrations.RunPython.noop),
    ]
