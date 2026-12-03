from django.db import migrations

RENAMES = {
    'UI': 'UI improvements',
    'Chat Agent': 'Copilot',
    'Signals Expansion': 'Signals Expansion & Enhancement',
    'Signals Enhancement': 'Signals Expansion & Enhancement',
    'Organizations Search': 'Organizations Database',
    'Decision Maker': 'Decision Maker Agents & Outreach tools',
    'People Profiling Agent': 'Decision Maker Agents & Outreach tools',
    'Outreach': 'Decision Maker Agents & Outreach tools',
}


def rename_areas(apps, schema_editor):
    Feature = apps.get_model('pipeline', 'Feature')
    for old, new in RENAMES.items():
        Feature.objects.filter(area=old).update(area=new)


class Migration(migrations.Migration):

    dependencies = [('pipeline', '0019_features')]

    operations = [migrations.RunPython(rename_areas, migrations.RunPython.noop)]
