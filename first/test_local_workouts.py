#test_local_workout.py
from decimal import Decimal
import base64
from io import BytesIO
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from unittest.mock import patch
from tempfile import TemporaryDirectory

from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import AdminProfile, Assessment, Equipment, ExerciseTemplate, Muscle, Program, User
from .smart_engine.analyzer import FitnessAnalyzer
from .smart_engine.exercise_selector import ExerciseSelector
from .smart_engine.workout_generator import WorkoutGenerator
from .smart_engine.split_generator import SplitGenerator
from .local_forms import ExerciseTemplateForm


class LocalWorkoutTests(TestCase):
    def setUp(self):
        self.media = TemporaryDirectory(prefix='myfit-test-')
        self.addCleanup(self.media.cleanup)
        media_settings = override_settings(MEDIA_ROOT=self.media.name)
        media_settings.enable()
        self.addCleanup(media_settings.disable)
        self.user = User.objects.create_user(username='local-athlete', role='athlete')
        self.assessment = Assessment.objects.create(
            user=self.user, age=30, gender='female', height=170, weight=Decimal('65.5'),
            goal='muscle', level='beginner', sessions_per_week=1, session_minutes=30,
            training_location='home', available_equipment='none', daily_activity='medium',
            stress_level='low', sleep_hours=7,
        )
        self.muscle = Muscle.objects.create(name='سینه', slug='chest')
        self.bodyweight = ExerciseTemplate.objects.create(
            name='شنا', slug='push-up-test', primary_muscle=self.muscle,
            location='both', difficulty='beginner', goals=['muscle'], compound=True,
            image='tests/photo.jpg', demo_gif='tests/demo.gif',
        )

    def test_equipment_is_a_hard_filter(self):
        dumbbell = Equipment.objects.create(name='دمبل', slug='dumbbell')
        bench = Equipment.objects.create(name='نیمکت', slug='bench')
        press = ExerciseTemplate.objects.create(
            name='پرس دمبل', slug='press-test', primary_muscle=self.muscle, location='both',
        )
        press.equipment.add(dumbbell, bench)
        self.assessment.available_equipment = 'dumbbell'
        selector = ExerciseSelector(self.assessment, FitnessAnalyzer(self.assessment).analyze())
        self.assertNotIn(press, selector.select())

    def test_active_exercise_requires_photo_and_video(self):
        form = ExerciseTemplateForm(dict(name='بدون رسانه', slug='no-media',
            primary_muscle=self.muscle.pk, difficulty='beginner', location='home',
            estimated_minutes=4, is_active='on'))
        self.assertFalse(form.is_valid())

    def test_engine_control_panel_requires_staff(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse('first:engine_controls')).status_code, 403)

    def test_switching_model_off_uses_rules(self):
        from .models import WorkoutEngineSettings
        WorkoutEngineSettings.objects.create(pk=1, model_enabled=False)
        self.assertEqual(WorkoutGenerator(self.assessment).generate()['fitness_profile'].analysis_data['decision_source'], 'rules')

    def test_focus_is_a_hard_filter(self):
        selector = ExerciseSelector(self.assessment, FitnessAnalyzer(self.assessment).analyze())
        self.assertEqual(selector.select(focus='legs'), [])

    def varied_catalog(self):
        for muscle_slug in ('quadriceps', 'glutes', 'back', 'core'):
            muscle = Muscle.objects.create(name=muscle_slug, slug=muscle_slug)
            for variant in range(3):
                ExerciseTemplate.objects.create(name=f'{muscle_slug}-{variant}', slug=f'{muscle_slug}-{variant}',
                    primary_muscle=muscle, difficulty='beginner', location='both',
                    goals=['muscle', 'strength'], estimated_minutes=4,
                    image='tests/photo.jpg', demo_gif='tests/demo.gif')
        for variant in range(2):
            ExerciseTemplate.objects.create(name=f'push-{variant}', slug=f'push-{variant}',
                primary_muscle=self.muscle, difficulty='beginner', location='both',
                goals=['muscle', 'strength'], estimated_minutes=4,
                image='tests/photo.jpg', demo_gif='tests/demo.gif')

    def test_three_full_body_days_are_balanced_and_not_identical(self):
        self.varied_catalog()
        self.assessment.sessions_per_week = 3
        self.assessment.session_minutes = 30
        result = WorkoutGenerator(self.assessment).generate()
        signatures = []
        for day in result['program'].workout_days.all():
            exercises = list(day.exercises.select_related('template__primary_muscle'))
            muscles = {e.template.primary_muscle.slug for e in exercises}
            self.assertTrue(muscles & {'quadriceps', 'glutes'})
            self.assertIn('chest', muscles)
            self.assertIn('back', muscles)
            self.assertLessEqual(day.estimated_minutes, 30)
            signatures.append(frozenset(e.template_id for e in exercises))
        self.assertEqual(len(set(signatures)), 3)

    def test_three_day_split_changes_with_experience_and_preference(self):
        self.assessment.sessions_per_week = 3
        self.assertEqual(SplitGenerator(self.assessment).generate()['type'], 'full_body')
        self.assessment.level = 'intermediate'
        self.assessment.experience_months = 12
        self.assertEqual(SplitGenerator(self.assessment).generate()['type'], 'upper_lower_full')
        self.assessment.training_split = 'push_pull_legs'
        split = SplitGenerator(self.assessment).generate()
        self.assertEqual(split['type'], 'push_pull_legs')
        self.assertEqual(split['focus_keys'], ['push', 'pull', 'legs'])

    def test_requested_split_has_separate_muscle_days(self):
        self.varied_catalog()
        self.assessment.sessions_per_week = 3
        self.assessment.training_split = 'push_pull_legs'
        result = WorkoutGenerator(self.assessment).generate()
        days = list(result['program'].workout_days.all())
        self.assertEqual([day.focus for day in days], ['push', 'pull', 'legs'])
        allowed = [{'chest','shoulders','triceps'}, {'back','biceps','shoulders'}, {'quadriceps','hamstrings','glutes','calves','core'}]
        for day, muscles in zip(days, allowed):
            actual = {e.template.primary_muscle.slug for e in day.exercises.select_related('template__primary_muscle')}
            self.assertTrue(actual <= muscles)

    def test_rear_shoulder_pull_is_not_a_push_exercise(self):
        from .models import MovementPattern
        shoulder = Muscle.objects.create(name='سرشانه', slug='shoulders')
        pull = MovementPattern.objects.create(name='کششی', slug='pull')
        face_pull = ExerciseTemplate.objects.create(name='فیس پول', slug='face-pull-test',
            primary_muscle=shoulder, movement_pattern=pull, difficulty='beginner', location='both',
            image='tests/photo.jpg', demo_gif='tests/demo.gif')
        selector = ExerciseSelector(self.assessment, FitnessAnalyzer(self.assessment).analyze())
        self.assertNotIn(face_pull, selector.select(focus='push'))
        self.assertIn(face_pull, selector.select(focus='pull'))

    def test_limited_bank_reports_repeated_days(self):
        self.assessment.sessions_per_week = 3
        result = WorkoutGenerator(self.assessment).generate()
        self.assertTrue(any('تنوع' in message for message in result['profile_data']['warnings']))

    def test_goal_and_recovery_change_prescription(self):
        self.assessment.goal = 'strength'
        strength = WorkoutGenerator(self.assessment).generate()['program'].workout_days.first().exercises.first()
        self.assessment.goal = 'endurance'
        endurance = WorkoutGenerator(self.assessment).generate()['program'].workout_days.first().exercises.first()
        self.assertLess(strength.reps, endurance.reps)
        self.assessment.level = 'advanced'
        self.assessment.experience_months = 24
        self.assessment.session_minutes = 90
        normal = WorkoutGenerator(self.assessment).generate()['program'].workout_days.first().exercises.first()
        self.assessment.sleep_hours = 4
        self.assessment.stress_level = 'high'
        self.assessment.daily_activity = 'high'
        poor = WorkoutGenerator(self.assessment).generate()['program'].workout_days.first().exercises.first()
        self.assertLess(poor.sets, normal.sets)

    def test_timed_exercise_is_prescribed_in_seconds(self):
        self.bodyweight.prescription_type = 'time'
        self.bodyweight.save()
        exercise = WorkoutGenerator(self.assessment).generate()['program'].workout_days.first().exercises.first()
        self.assertEqual(exercise.reps, 0)
        self.assertTrue(15 <= exercise.hold_seconds <= 45)

    def test_bodyweight_needs_no_equipment(self):
        equipment = Equipment.objects.create(name='وزن بدن', slug='bodyweight')
        self.bodyweight.equipment.add(equipment)
        selector = ExerciseSelector(self.assessment, FitnessAnalyzer(self.assessment).analyze())
        self.assertIn(self.bodyweight, selector.select())

    def test_trained_model_actually_prescribes_exercises(self):
        result = WorkoutGenerator(self.assessment).generate()
        analysis = result['fitness_profile'].analysis_data
        self.assertEqual(analysis['decision_source'], 'local_ml')
        self.assertTrue(all(d['source'] == 'local_ml' and d['ranking_source'] == 'local_ml' for d in analysis['decisions']))
        self.assertTrue(all(1 <= d['sets'] <= 3 and 8 <= d['reps'] <= 12 for d in analysis['decisions']))

    def test_injury_requires_review_without_replacing_program(self):
        previous = Program.objects.create(athlete=self.user, title='قبلی')
        self.assessment.has_injury = True
        self.assessment.injury_description = 'درد زانو'
        self.assessment.save()
        with self.assertRaises(ValidationError):
            WorkoutGenerator(self.assessment).generate()
        previous.refresh_from_db()
        self.assertTrue(previous.is_active)

    def test_one_session_and_real_time_budget(self):
        result = WorkoutGenerator(self.assessment).generate()
        self.assertEqual(result['program'].sessions_per_week, 1)
        self.assertEqual(result['program'].workout_days.count(), 1)
        day = result['program'].workout_days.get()
        self.assertLessEqual(day.estimated_minutes, self.assessment.session_minutes)
        self.assertTrue(day.exercises.exists())
        self.assertIn(result['fitness_profile'].analysis_data['decision_source'], ['local_ml', 'rules'])

    def test_empty_bank_keeps_previous_program(self):
        previous = Program.objects.create(athlete=self.user, title='قبلی')
        self.bodyweight.is_active = False
        self.bodyweight.save()
        with self.assertRaises(ValidationError):
            WorkoutGenerator(self.assessment).generate()
        previous.refresh_from_db()
        self.assertTrue(previous.is_active)
        self.assertEqual(Program.objects.count(), 1)

    def test_invalid_input_does_not_overwrite_assessment(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('first:submit_assessment'), {'height': '0', 'goal': 'bogus'})
        self.assertEqual(response.status_code, 400)
        self.assessment.refresh_from_db()
        self.assertEqual(self.assessment.height, 170)

    def test_failed_generation_rolls_back_assessment(self):
        self.client.force_login(self.user)
        data = dict(age=35, gender='female', height=172, weight='66.5', goal='muscle',
                    level='beginner', sessions_per_week=1, session_minutes=30,
                    training_location='home', available_equipment='none', experience_months=0,
                    daily_activity='medium', stress_level='low', sleep_hours=7)
        with patch('first.views.WorkoutGenerator.generate', side_effect=ValidationError('بانک ناکافی')):
            response = self.client.post(reverse('first:submit_assessment'), data)
        self.assertEqual(response.status_code, 400)
        self.assessment.refresh_from_db()
        self.assertEqual(self.assessment.height, 170)

    def test_exercise_panel_permissions_and_creation(self):
        url = reverse('first:exercise_library')
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(url).status_code, 403)
        self.user.is_staff = True
        self.user.save()
        AdminProfile.objects.create(user=self.user, role='programs')
        self.assertEqual(self.client.get(url).status_code, 200)
        animation = BytesIO()
        Image.new('RGB', (8, 8), 'white').save(animation, format='GIF', save_all=True,
            append_images=[Image.new('RGB', (8, 8), 'black')], duration=750, loop=0)
        response = self.client.post(reverse('first:exercise_create'), dict(
            name='حرکت جدید', slug='new-test', primary_muscle=self.muscle.pk,
            difficulty='beginner', location='home', goals=['muscle'],
            estimated_minutes=4, is_active='on', prescription_type='reps',
            demo_gif=SimpleUploadedFile('demo.gif', animation.getvalue(), content_type='image/gif'),
            image=SimpleUploadedFile('test.gif', base64.b64decode('R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7'), content_type='image/gif'),
        ))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(ExerciseTemplate.objects.filter(slug='new-test').exists())

    def test_static_image_cannot_be_uploaded_as_animation(self):
        file = SimpleUploadedFile('static.gif', base64.b64decode('R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7'), content_type='image/gif')
        form = ExerciseTemplateForm(files={'demo_gif': file}, data={})
        self.assertFalse(form.is_valid())
        self.assertIn('demo_gif', form.errors)

    def test_tutorial_displays_local_gif_without_external_embed(self):
        from django.template.loader import render_to_string
        self.bodyweight.video_url = 'https://www.youtube.com/watch?v=5Y3KW5rWMh4'
        html = render_to_string('dashboard/exercise_media.html', {'template': self.bodyweight})
        self.assertIn('/media/tests/demo.gif', html)
        self.assertNotIn('<iframe', html)
        self.assertNotIn('youtube', html)

    def test_model_missing_uses_logged_fallback(self):
        with patch('first.smart_engine.ml_model.MODEL_PATH', '/missing/model.json'):
            result = WorkoutGenerator(self.assessment).generate()
        self.assertEqual(result['fitness_profile'].analysis_data['decision_source'], 'rules')
        self.assertTrue(result['fitness_profile'].analysis_data['fallback_reason'])
