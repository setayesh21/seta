"""Integration tests for adopting public programs and guided workout feedback."""
import json

from django.test import TestCase
from django.urls import reverse

from .models import (
    Exercise, Profile, Program, PublicExercise, PublicProgram, PublicWorkoutDay,
    User, WorkoutLog, WorkoutSetEffort,
)


class ProgramFlowTests(TestCase):
    def setUp(self):
        self.athlete = User.objects.create_user(username='flow-athlete', password='test-password-123', role='athlete')
        Profile.objects.get_or_create(user=self.athlete, defaults={'role': 'athlete'})
        self.other = User.objects.create_user(username='other-athlete', password='test-password-123', role='athlete')
        Profile.objects.get_or_create(user=self.other, defaults={'role': 'athlete'})
        self.public = PublicProgram.objects.create(
            title='آماده برای شروع', goal='fat_loss', level='beginner', sessions_per_week=2,
        )
        self.day = PublicWorkoutDay.objects.create(
            program=self.public, title='روز نخست', focus='legs', weekday=1, order=1,
            estimated_minutes=30,
        )
        self.exercise = PublicExercise.objects.create(
            workout_day=self.day, name='اسکوات', sets=2, reps=10, rest_seconds=5, notes='زانوها کنترل‌شده',
        )
        self.detail_url = reverse('first:public_program_detail', args=[self.public.pk])
        self.add_url = reverse('first:add_public_program', args=[self.public.pk])

    def adopt(self):
        self.client.force_login(self.athlete)
        response = self.client.post(self.add_url)
        self.assertRedirects(response, self.detail_url)
        return Program.objects.get(athlete=self.athlete, source_public_program=self.public)

    def test_detail_is_analytics_not_progress_checklist(self):
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'نقشهٔ درگیری عضلات')
        self.assertContains(response, 'pf-hero-compact')
        self.assertContains(response, 'pf-hero-anatomy')
        self.assertContains(response, 'pf-hero-goals')
        self.assertContains(response, 'pf-metrics')
        self.assertContains(response, 'pf-hero-v4')
        self.assertContains(response, 'js/program_detail.js')
        self.assertContains(response, 'pf-intro-suitability')
        self.assertContains(response, 'pf-metric-top', count=4)
        self.assertContains(response, 'pf-donut')
        self.assertContains(response, 'pf-reveal')
        self.assertContains(response, 'pf-movement-entrance')
        self.assertContains(response, 'pf-section-intro pf-reveal')
        self.assertContains(response, 'pf-day pf-reveal')
        self.assertContains(response, 'program_detail.js?v=8')
        self.assertNotContains(response, 'pf-metric-copy')
        self.assertNotContains(response, 'pf-deep-dive')
        self.assertNotContains(response, 'pf-region-list')
        self.assertNotContains(response, 'pf-timeline')
        self.assertNotContains(response, 'pf-bottom-cta')
        self.assertNotContains(response, '<details class="pf-day" open')
        self.assertNotContains(response, 'pd-exercise-check')
        self.assertContains(response, 'ورود و افزودن به پروفایل')

    def test_saved_status_is_below_actions_not_next_to_button(self):
        self.adopt()
        response = self.client.get(self.detail_url)
        self.assertContains(response, 'pf-saved-status')
        self.assertContains(response, 'این برنامه در پروفایل شما ذخیره شده است.')
        content = response.content.decode()
        action_start = content.index('<div class="pf-action-row">')
        action_end = content.index('</div>', action_start)
        saved_start = content.index('<div class="pf-saved-status"', action_end)
        self.assertLess(action_end, saved_start)
        self.assertLess(saved_start, content.index('<p class="pf-hint">', action_end))
        self.assertNotIn('pf-saved-status', content[action_start:action_end])

    def test_public_page_does_not_show_saved_badge(self):
        response = self.client.get(self.detail_url)
        self.assertNotContains(response, 'pf-saved-status')
        self.assertContains(response, 'pf-intro-kicker')

    def test_metric_charts_reflect_only_current_program(self):
        response = self.client.get(self.detail_url)
        charts = response.context['metric_charts']
        self.assertEqual(sum(cell['filled'] for cell in charts['sessions']), 2)
        self.assertEqual(sum(cell['filled'] for cell in charts['exercises']), 1)
        self.assertEqual(sum(cell['filled'] for cell in charts['weeks']), self.public.duration_weeks)
        self.assertEqual([level['selected'] for level in charts['levels']], [True, False, False])
        self.assertContains(response, 'pf-session-cell', count=7)
        self.assertContains(response, 'pf-session-day', count=7)
        self.assertContains(response, 'data-session-count="2"')
        self.assertContains(response, 'نمونهٔ چیدمان روزها، نه زمان‌بندی قطعی')
        self.assertEqual([cell['day_name'] for cell in charts['sessions']],
                         ['شنبه', 'یکشنبه', 'دوشنبه', 'سه‌شنبه', 'چهارشنبه', 'پنجشنبه', 'جمعه'])
        self.assertEqual([i for i, cell in enumerate(charts['sessions']) if cell['filled']], [0, 2])
        self.assertContains(response, 'pf-exercise-cell', count=12)
        self.assertContains(response, 'pf-week-cell', count=12)
        self.assertContains(response, 'pf-level-step', count=3)
        self.assertNotContains(response, 'میانگین دیگران')

    def test_metric_charts_show_counts_above_visual_display_window(self):
        self.public.sessions_per_week = 9
        self.public.duration_weeks = 15
        self.public.level = 'advanced'
        self.public.save(update_fields=['sessions_per_week', 'duration_weeks', 'level'])
        for index in range(15):
            PublicExercise.objects.create(workout_day=self.day, name=f'اضافی {index}', order=index + 2)
        response = self.client.get(self.detail_url)
        charts = response.context['metric_charts']
        self.assertEqual(charts['sessions_extra'], 2)
        self.assertEqual(charts['exercises_extra'], 4)
        self.assertEqual(charts['weeks_extra'], 3)
        self.assertEqual(len(charts['exercises']), 12)
        self.assertEqual(len(charts['weeks']), 12)
        self.assertEqual([level['selected'] for level in charts['levels']], [False, False, True])
        self.assertContains(response, 'حرکت بیشتر')
        self.assertContains(response, 'هفتهٔ بیشتر')
        self.assertContains(response, 'جلسهٔ بیشتر')

    def test_login_required_and_get_is_read_only(self):
        response = self.client.post(self.add_url)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Program.objects.exists())
        self.client.force_login(self.athlete)
        self.assertEqual(self.client.get(self.add_url).status_code, 405)

    def test_adoption_copies_once_and_keeps_existing_program(self):
        old = Program.objects.create(athlete=self.athlete, title='برنامه قدیمی', is_active=True)
        saved = self.adopt()
        self.assertEqual(saved.workout_days.count(), 1)
        cloned = saved.workout_days.first().exercises.get()
        self.assertEqual((cloned.sets, cloned.reps, cloned.rest_seconds), (2, 10, 5))
        self.assertFalse(Program.objects.get(pk=old.pk).is_active)
        self.assertTrue(saved.is_active)
        self.client.post(self.add_url)
        self.assertEqual(Program.objects.filter(athlete=self.athlete, source_public_program=self.public).count(), 1)
        self.assertEqual(saved.workout_days.count(), 1)

    def test_other_user_cannot_activate_saved_program(self):
        saved = self.adopt()
        self.client.force_login(self.other)
        self.assertEqual(self.client.post(reverse('first:activate_saved_program', args=[saved.pk])).status_code, 404)

    def test_guided_session_saves_one_rpe_per_set_and_finishes(self):
        program = self.adopt()
        day = program.workout_days.first()
        response = self.client.post(reverse('first:start_workout'), {'day_id': day.pk})
        log = WorkoutLog.objects.get(athlete=self.athlete)
        self.assertRedirects(response, reverse('first:workout_session', args=[log.pk]))
        self.assertFalse(log.completed)
        session = self.client.get(reverse('first:workout_session', args=[log.pk]))
        self.assertContains(session, 'راهنمای تصویری حرکت')
        self.assertContains(session, 'gw-session')
        self.assertContains(session, 'gw-timer-progress')
        self.assertContains(session, 'gd-rest-plus')
        self.assertContains(session, 'gd-rest-minus')
        self.assertContains(session, 'gd-rest-coach')
        self.assertContains(session, 'gw-movement-summary')
        self.assertContains(session, 'gw-safety')
        self.assertContains(session, 'gw-media-stage')
        self.assertContains(session, 'gd-rate-panel')
        self.assertContains(session, 'gd-exercises-data')
        self.assertContains(session, 'gd-recorded-data')
        self.assertNotContains(session, 'pf-timer-ring')
        endpoint = reverse('first:record_set_effort', args=[log.pk])
        ex = Exercise.objects.get(workout_day=day)
        payload = dict(exercise_id=ex.pk, set_number=1, difficulty=8, elapsed_seconds=24)
        self.assertEqual(self.client.post(endpoint, data=json.dumps(payload), content_type='application/json').status_code, 200)
        self.assertEqual(WorkoutSetEffort.objects.get(workout_log=log).difficulty, 8)
        self.assertEqual(self.client.post(endpoint, data=json.dumps(payload), content_type='application/json').status_code, 409)
        finish_url = reverse('first:finish_workout', args=[log.pk])
        self.assertRedirects(self.client.post(finish_url), reverse('first:workout_session', args=[log.pk]))
        payload.update(set_number=2, difficulty=9)
        self.assertEqual(self.client.post(endpoint, data=json.dumps(payload), content_type='application/json').status_code, 200)
        self.assertRedirects(self.client.post(finish_url), reverse('first:workout_feedback', args=[log.pk]))
        log.refresh_from_db()
        self.assertTrue(log.completed)
        self.assertEqual(WorkoutSetEffort.objects.filter(workout_log=log).count(), 2)
        self.assertContains(self.client.get(reverse('first:athlete_dashboard')), 'پیشنهاد هوشمند')

    def test_rejects_invalid_effort_and_cross_account_access(self):
        saved = self.adopt()
        self.client.post(reverse('first:start_workout'), {'day_id': saved.workout_days.first().pk})
        log = WorkoutLog.objects.get(athlete=self.athlete)
        endpoint = reverse('first:record_set_effort', args=[log.pk])
        ex = saved.workout_days.first().exercises.first()
        for payload in [
            dict(exercise_id=ex.pk, set_number=3, difficulty=5),
            dict(exercise_id=ex.pk, set_number=1, difficulty=11),
            dict(exercise_id=ex.pk, set_number=1, difficulty=5, elapsed_seconds=-1),
        ]:
            self.assertEqual(self.client.post(endpoint, data=json.dumps(payload), content_type='application/json').status_code, 400)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(reverse('first:workout_session', args=[log.pk])).status_code, 404)
        self.assertEqual(self.client.post(endpoint, data=json.dumps(dict(exercise_id=ex.pk, set_number=1, difficulty=7)),
                                          content_type='application/json').status_code, 404)
        self.assertFalse(WorkoutSetEffort.objects.exists())
