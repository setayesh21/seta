from django.db import transaction

from ..models import (
    Program,
    WorkoutDay,
    Exercise,
    FitnessProfile,
    ProgramGeneration,
)

from .analyzer import FitnessAnalyzer
from .exercise_selector import ExerciseSelector
from .split_generator import SplitGenerator


class WorkoutGenerator:

    def __init__(self, assessment):
        self.assessment = assessment

        self.analyzer = FitnessAnalyzer(
            assessment
        )

    def exercises_count(self, profile_data):
        minutes = int(
            self.assessment.session_minutes or 45
        )

        max_exercises = profile_data.get(
            'max_exercises',
            5
        )

        if minutes <= 30:
            count = 4
        elif minutes <= 45:
            count = 5
        elif minutes <= 60:
            count = 6
        elif minutes <= 75:
            count = 7
        else:
            count = max_exercises

        return min(
            count,
            max_exercises
        )


    def get_focus_key(self, focus):
        focus = focus.lower()

        if 'بالاتنه' in focus:
            return 'upper'

        if 'پایین' in focus:
            return 'lower'

        if 'پوش' in focus:
            return 'push'

        if 'پول' in focus:
            return 'pull'

        if 'پا' in focus or 'لگ' in focus:
            return 'legs'

        return 'full_body'

    def create_exercise(
        self,
        workout_day,
        template,
        order,
        profile_data
    ):
        rep_min, rep_max = profile_data['rep_range']

        sets = profile_data['base_sets']

        volume_multiplier = profile_data[
            'volume_multiplier'
        ]

        sets = max(
            2,
            round(sets * volume_multiplier)
        )

        # حرکات سنگین‌تر اول جلسه
        if template.compound:
            sets = max(sets, 3)

        return Exercise.objects.create(
            workout_day=workout_day,
            template=template,
            name=template.name,
            sets=sets,
            reps=rep_max,
            order=order,
            rest_seconds=120 if template.compound else 75,
            target_rir=profile_data['target_rir'],
            tempo='کنترل‌شده',
            notes=(
                f'{rep_min}-{rep_max} تکرار | '
                f'RIR {profile_data["target_rir"]}'
            ),
        )

    @transaction.atomic
    def generate(self):
        profile_data = self.analyzer.analyze()

        split = SplitGenerator(
            self.assessment
        ).generate()

        selector = ExerciseSelector(
            self.assessment,
            profile_data
        )

        # برنامه‌های هوشمند قبلی غیرفعال شوند
        Program.objects.filter(
            athlete=self.assessment.user,
            program_type='smart',
            is_active=True
        ).update(
            is_active=False
        )

        program = Program.objects.create(
            athlete=self.assessment.user,
            title=(
                f'برنامه هوشمند '
                f'{profile_data["goal_name"]}'
            ),
            program_type='smart',
            split_type=split['type'],
            duration_weeks=4,
            sessions_per_week=split['sessions'],
        )

        exercise_count = self.exercises_count(
            profile_data
        )

        for index, focus in enumerate(
            split['focuses']
        ):
            weekday = split['weekdays'][index]

            focus_key = self.get_focus_key(
                focus
            )

            templates = selector.select(
                count=exercise_count,
                focus=focus_key
            )

            workout_day = WorkoutDay.objects.create(
                program=program,
                weekday=weekday,
                title=focus,
                focus=focus_key,
                estimated_minutes=(
                    self.assessment.session_minutes
                ),
                order=index + 1,
                muscle_group=focus,
            )

            for exercise_index, template in enumerate(
                templates
            ):
                self.create_exercise(
                    workout_day=workout_day,
                    template=template,
                    order=exercise_index + 1,
                    profile_data=profile_data,
                )

        fitness_profile, _ = FitnessProfile.objects.update_or_create(
            user=self.assessment.user,
            defaults={
                'assessment': self.assessment,
                'bmi': profile_data['bmi'],
                'bmi_category': profile_data['bmi_category'],
                'recovery_score': profile_data['recovery_score'],
                'recovery_level': profile_data['recovery_level'],
                'training_capacity': profile_data['training_capacity'],
                'recommended_split': split['type'],
                'volume_multiplier': profile_data['volume_multiplier'],
                'intensity_multiplier': profile_data['intensity_multiplier'],
                'recommended_volume': (
                    exercise_count
                ),
                'recommended_intensity': (
                    profile_data['intensity_multiplier']
                ),
                'summary': profile_data['summary'],
                'analysis_data': profile_data,
                'engine_version': '1.0',
            }
        )

        ProgramGeneration.objects.create(
                user=self.assessment.user,
                assessment=self.assessment,
                program=program,
                engine_version='1.0',
                result_data={
                    'input': profile_data,
                    'program_id': program.id,
                    'split': split,
                    'exercise_count': exercise_count,
                },
                status='completed',
        )

        return {
            'program': program,
            'fitness_profile': fitness_profile,
            'profile_data': profile_data,
            'split': split,
        }