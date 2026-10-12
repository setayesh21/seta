import math
from collections import Counter

from django.core.exceptions import ValidationError
from django.db import transaction

from ..models import User, Program, WorkoutDay, Exercise, FitnessProfile, ProgramGeneration, WorkoutEngineSettings
from .analyzer import FitnessAnalyzer
from .exercise_selector import ExerciseSelector
from .ml_model import LocalWorkoutModel
from .split_generator import SplitGenerator
from .training import policy_labels


class WorkoutGenerator:
    def __init__(self, assessment):
        self.assessment = assessment
        self.analyzer = FitnessAnalyzer(assessment)

    def exercises_count(self, profile_data):
        return min(max(1, (self.assessment.session_minutes - 5) // 5), profile_data['max_exercises'])

    def prescription(self, template, profile, selector, focus, time_budget=None):
        description = selector.describe(template, focus)
        prediction = selector.model.predict(profile, description)
        minimum, maximum = profile['rep_range']
        _, (sets, reps, rest) = policy_labels(profile, description, profile['policy'])
        source = 'rules'
        if prediction and prediction['dose'] is not None:
            sets, reps, rest = map(round, prediction['dose'])
            source = 'local_ml'
        max_sets = {'beginner': 3, 'intermediate': 4, 'advanced': 5}[profile['level']]
        if profile['recovery_score'] < 65:
            max_sets = min(max_sets, 2)
        sets = max(1, min(sets, max_sets))
        reps = max(minimum, min(reps, maximum))
        rest = max(60, min(rest, 180))
        hold_seconds = max(15, min(45, reps * 3)) if template.prescription_type == 'time' else None
        work_seconds = hold_seconds or reps * 3
        def duration(number_of_sets):
            return max(template.estimated_minutes, math.ceil((number_of_sets * work_seconds + (number_of_sets - 1) * rest + 30) / 60))
        minutes = duration(sets)
        time_capped = False
        while time_budget is not None and minutes > time_budget and sets > 1:
            sets -= 1
            minutes = duration(sets)
            time_capped = True
        return {'sets': sets, 'reps': 0 if hold_seconds else reps, 'hold_seconds': hold_seconds,
                'rest_seconds': rest, 'minutes': minutes, 'source': source, 'time_capped': time_capped}

    @transaction.atomic
    def generate(self):
        self.assessment.full_clean()
        if not 1 <= self.assessment.sessions_per_week <= 6 or not 15 <= self.assessment.session_minutes <= 180:
            raise ValidationError('تعداد روزها یا زمان تمرین خارج از محدوده است.')
        if self.assessment.age < 18 or self.assessment.has_injury or self.assessment.restrictions.exists():
            raise ValidationError('برای سن زیر ۱۸ سال یا آسیب و محدودیت ثبت‌شده، برنامه باید توسط مربی بررسی شود.')
        User.objects.select_for_update().get(pk=self.assessment.user_id)
        profile = self.analyzer.analyze()
        settings = WorkoutEngineSettings.current()
        profile['policy'] = settings.policy
        rule = settings.policy['goals'][profile['goal']]
        profile['rep_range'] = (rule['rep_min'], rule['rep_max'])
        split = SplitGenerator(self.assessment, profile['recovery_score']).generate()
        model = LocalWorkoutModel(settings.policy, settings.model_enabled, settings.ranking_enabled, settings.dose_enabled)
        selector = ExerciseSelector(self.assessment, profile, model)
        count = self.exercises_count(profile)
        schedule, decisions, warnings = [], [], []
        usage, weekly_sets = Counter(), Counter()
        signatures = set()
        for index, title in enumerate(split['focuses']):
            focus = split['focus_keys'][index]
            candidates = selector.session_candidates(focus, usage, index)
            chosen, elapsed = [], 5
            for position, template in enumerate(candidates):
                slots = min(count - len(chosen) - 1, len(candidates) - position - 1)
                future = candidates[position + 1:position + 1 + slots]
                reserve = sum(item.estimated_minutes for item in future)
                dose = self.prescription(template, profile, selector, focus,
                    time_budget=self.assessment.session_minutes - elapsed - reserve)
                if elapsed + dose['minutes'] <= self.assessment.session_minutes:
                    chosen.append((template, dose))
                    elapsed += dose['minutes']
                if len(chosen) >= count:
                    break
            if not chosen:
                raise ValidationError(f'برای جلسه «{title}» حرکت مناسبِ تجهیزات، سطح و زمان شما وجود ندارد. بانک حرکات باید تکمیل شود.')
            if len(chosen) < count:
                warnings.append(f'جلسه {index + 1}: تعداد حرکات به ظرفیت بانک و زمان موجود محدود شد.')
            signature = frozenset(template.pk for template, _ in chosen)
            if signature in signatures:
                warnings.append(f'جلسه {index + 1}: بانک حرکات متناسب با شرایط شما برای تنوع بیشتر کافی نیست؛ برخی جلسات حرکات یکسان دارند.')
            signatures.add(signature)
            muscles = {template.primary_muscle.slug for template, _ in chosen}
            if focus == 'full_body':
                required = [('پا و سرینی', {'quadriceps','hamstrings','glutes'}),
                            ('سینه و سرشانه', {'chest','shoulders'}), ('پشت', {'back'})]
                missing = [name for name, slugs in required if not muscles & slugs]
                if missing:
                    warnings.append(f'جلسه {index + 1}: پوشش {"، ".join(missing)} به‌دلیل بانک حرکات، تجهیزات یا زمان کامل نیست.')
            for template, dose in chosen:
                usage[template.pk] += 1
                weekly_sets[template.primary_muscle.slug] += dose['sets']
            schedule.append((title, focus, elapsed, chosen))

        program = Program.objects.create(athlete=self.assessment.user, title=f'برنامه هوشمند {profile["goal_name"]}',
            program_type='smart', split_type=split['type'], duration_weeks=4, sessions_per_week=split['sessions'])
        for index, (title, focus, elapsed, chosen) in enumerate(schedule):
            day = WorkoutDay.objects.create(program=program, weekday=split['weekdays'][index], title=title,
                focus=focus, estimated_minutes=elapsed, order=index + 1, muscle_group=title)
            for order, (template, dose) in enumerate(chosen, 1):
                Exercise.objects.create(workout_day=day, template=template, name=template.name,
                    sets=dose['sets'], reps=dose['reps'], rest_seconds=dose['rest_seconds'], order=order,
                    hold_seconds=dose['hold_seconds'],
                    target_rir=profile['target_rir'], tempo='کنترل‌شده',
                    notes=template.tips or f'تکرار کنترل‌شده؛ {profile["target_rir"]} تکرار در توان باقی بماند.')
                decisions.append({'template_id': template.pk, 'day': index + 1, **dose,
                    'ranking_source': 'local_ml' if model.data and model.data['enabled']['rank'] and not model.fallback_reason else 'rules'})
        ml_used = any(d['source'] == 'local_ml' or d['ranking_source'] == 'local_ml' for d in decisions)
        profile.update(decision_source='local_ml' if ml_used else 'rules',
                       fallback_reason=model.fallback_reason, warnings=warnings,
                       training_origin='synthetic_policy_labels_public_exercise_features' if ml_used else '',
                       model_version=model.version, decisions=decisions,
                       split_name=split['name'], split_reason=split['reason'],
                       weekly_sets=dict(weekly_sets), unique_exercises=len(usage),
                       composition_source='balanced_rules_with_weekly_variation',
                       plan_version='balanced-weekly-1',
                       personalization_summary='حرکات از نظر سطح، محل، وسایل و محدودیت‌ها بررسی شدند؛ هدف و ناحیه اولویت‌دار بر رتبه‌بندی و سن، سابقه، خواب و استرس بر حجم تمرین اثر دارند. قد و وزن برای گزارش شاخص بدنی استفاده می‌شوند و معیار تعیین وزنه نیستند.')
        fitness_profile, _ = FitnessProfile.objects.update_or_create(user=self.assessment.user, defaults={
            'assessment': self.assessment, 'bmi': profile['bmi'], 'bmi_category': profile['bmi_category'],
            'recovery_score': profile['recovery_score'], 'recovery_level': profile['recovery_level'],
            'training_capacity': profile['training_capacity'], 'recommended_split': split['type'],
            'volume_multiplier': profile['volume_multiplier'], 'intensity_multiplier': profile['intensity_multiplier'],
            'recommended_volume': str(count),
            'recommended_intensity': str(profile['intensity_multiplier']),
            'summary': profile['summary'], 'analysis_data': profile, 'engine_version': model.version})
        ProgramGeneration.objects.create(user=self.assessment.user, assessment=self.assessment, program=program,
            engine_version=model.version, status='completed', result_data={'input': profile, 'split': split, 'decisions': decisions})
        Program.objects.filter(athlete=self.assessment.user, program_type='smart', is_active=True).exclude(pk=program.pk).update(is_active=False)
        return {'program': program, 'fitness_profile': fitness_profile, 'profile_data': profile, 'split': split}
