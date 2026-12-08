from django.db import migrations, models

# The two setups that were written into the code before teams moved to the database.
EXISTING = [('stevanato', 'Stevanato', 'stevanatogroup.com'), ('mabion', 'Mabion', 'mabion.eu')]


def seed(apps, schema_editor):
    TeamPortal = apps.get_model('sharepoint', 'TeamPortal')
    for slug, name, domain in EXISTING:
        TeamPortal.objects.get_or_create(slug=slug, defaults={'name': name, 'email_domain': domain})


class Migration(migrations.Migration):
    dependencies = [('sharepoint', '0007_watchlist')]
    operations = [
        migrations.CreateModel(
            name='TeamPortal',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('slug', models.SlugField(max_length=40, unique=True)),
                ('name', models.CharField(max_length=200)),
                ('email_domain', models.CharField(blank=True, default='', max_length=200)),
                ('logo_url', models.URLField(blank=True, default='', max_length=500)),
                ('bd_enabled', models.BooleanField(default=True)),
                ('rd_enabled', models.BooleanField(default=False)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
            options={'ordering': ['name']},
        ),
        migrations.RunPython(seed, migrations.RunPython.noop),
    ]
