# Generated for the visual site customizer

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('first', '0016_adminprofile'),
    ]

    operations = [
        migrations.CreateModel(
            name='SiteCustomization',
            fields=[
                (
                    'key',
                    models.CharField(
                        default='global',
                        editable=False,
                        max_length=32,
                        primary_key=True,
                        serialize=False,
                    ),
                ),
                ('data', models.JSONField(blank=True, default=dict)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
        ),
    ]
