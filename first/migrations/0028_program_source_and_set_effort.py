from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ('first', '0027_workoutlog_started_at'),
    ]

    operations = [

        migrations.AddField(
            model_name='program',
            name='source_public_program',
            field=models.ForeignKey(blank=True, null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='athlete_copies', to='first.publicprogram',
                help_text='Source of this saved public training plan'),
        ),
        migrations.AddConstraint(model_name='program',
            constraint=models.UniqueConstraint(fields=('athlete', 'source_public_program'),
                name='one_public_program_per_athlete')),

        migrations.CreateModel(
            name='WorkoutSetEffort',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('set_number', models.PositiveSmallIntegerField()),
                ('difficulty', models.PositiveSmallIntegerField(help_text='RPE from 1 to 10')),
                ('elapsed_seconds', models.PositiveIntegerField(default=0)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('exercise', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='set_efforts', to='first.exercise')),
                ('workout_log', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='set_efforts', to='first.workoutlog')),
            ],
            options={'ordering': ['exercise__order', 'set_number']},
        ),
        migrations.AddConstraint(model_name='workoutseteffort',
            constraint=models.UniqueConstraint(fields=('workout_log','exercise','set_number'),
                name='unique_effort_per_workout_set')),
        migrations.AddConstraint(model_name='workoutseteffort',
            constraint=models.CheckConstraint(condition=models.Q(difficulty__gte=1, difficulty__lte=10),
                name='valid_workout_set_rpe')),
    ]
