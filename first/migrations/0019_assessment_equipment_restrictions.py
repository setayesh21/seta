from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('first', '0018_publicprogram')]
    operations = [
        migrations.AddField(model_name='assessment', name='equipment',
            field=models.ManyToManyField(blank=True, related_name='assessments', to='first.equipment')),
        migrations.AddField(model_name='assessment', name='restrictions',
            field=models.ManyToManyField(blank=True, related_name='assessments', to='first.restriction')),
    ]
