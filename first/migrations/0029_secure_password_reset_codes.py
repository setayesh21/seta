from django.contrib.auth.hashers import make_password
from django.db import migrations, models


def hash_existing_reset_codes(apps, schema_editor):
    PasswordResetCode = apps.get_model('first', 'PasswordResetCode')
    for reset_code in PasswordResetCode.objects.all().iterator():
        reset_code.code = make_password(reset_code.code)
        reset_code.save(update_fields=['code'])


class Migration(migrations.Migration):
    dependencies = [
        ('first', '0028_program_source_and_set_effort'),
    ]

    operations = [
        migrations.AlterField(
            model_name='passwordresetcode',
            name='code',
            field=models.CharField(max_length=128),
        ),
        migrations.RunPython(hash_existing_reset_codes, migrations.RunPython.noop),
    ]
