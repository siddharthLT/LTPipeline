from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [('pipeline', '0022_feature_jtbd_requested_by')]

    operations = [
        migrations.CreateModel(
            name='AccountRequirement',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('requirement', models.TextField(verbose_name='Requirement asked')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('account', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='requirements', to='pipeline.account')),
                ('feature', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='from_requirements', to='pipeline.feature')),
                ('jtbds', models.ManyToManyField(blank=True, related_name='requirements', to='pipeline.featurejtbd', verbose_name='Tied to JTBD')),
            ],
            options={'ordering': ['id']},
        ),
    ]
