from pathlib import Path

from django.core.files.storage import default_storage
from django.db import migrations, models

import first.private_storage


def move_expert_documents_to_private_storage(apps, schema_editor):
    ExpertVerification = apps.get_model('first', 'ExpertVerification')
    private_storage = first.private_storage.private_expert_document_storage

    for verification in ExpertVerification.objects.all().iterator():
        for field_name, folder in (
            ('certificate', 'certificates'),
            ('identity_document', 'identity'),
            ('additional_document', 'additional'),
        ):
            old_name = getattr(verification, field_name)
            if not old_name:
                continue

            if not default_storage.exists(old_name):
                setattr(verification, field_name, '')
                verification.save(update_fields=[field_name])
                continue

            with default_storage.open(old_name, 'rb') as source:
                new_name = private_storage.save(
                    f'{folder}/{Path(old_name).name}',
                    source,
                )

            setattr(verification, field_name, new_name)
            verification.save(update_fields=[field_name])
            default_storage.delete(old_name)


class Migration(migrations.Migration):
    dependencies = [
        ('first', '0029_secure_password_reset_codes'),
    ]

    operations = [
        migrations.RunPython(
            move_expert_documents_to_private_storage,
            migrations.RunPython.noop,
        ),
        migrations.AlterField(
            model_name='expertverification',
            name='certificate',
            field=models.FileField(
                blank=True,
                null=True,
                upload_to='certificates/',
                storage=first.private_storage.private_expert_document_storage,
            ),
        ),
        migrations.AlterField(
            model_name='expertverification',
            name='identity_document',
            field=models.FileField(
                blank=True,
                null=True,
                upload_to='identity/',
                storage=first.private_storage.private_expert_document_storage,
            ),
        ),
        migrations.AlterField(
            model_name='expertverification',
            name='additional_document',
            field=models.FileField(
                blank=True,
                null=True,
                upload_to='additional/',
                storage=first.private_storage.private_expert_document_storage,
            ),
        ),
    ]
