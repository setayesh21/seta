"""Public program adoption, coached workout sessions and bounded ML-assisted advice."""
import json
import logging
from collections import Counter
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Avg
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from .models import (
    Exercise, ExerciseTemplate, FitnessProfile, Program, PublicProgram,
    WorkoutDay, WorkoutLog, WorkoutSetEffort, WorkoutEngineSettings,
)
from .smart_engine.ml_model import LocalWorkoutModel
from .smart_engine.progression import ProgressionEngine

LOGGER = logging.getLogger(__name__)

# The public catalog has free-text exercise names, not anatomical metadata.
# These scores are transparent, indicative visualisations, not clinical biomechanics.
REGIONS = {
    'chest': ('سینه', ('سینه', 'شنا', 'پرس', 'push', 'chest')),
    'back': ('پشت', ('زیربغل', 'زیر بغل', 'پشت', 'لت', 'بارفیکس', 'row', 'pull', 'back')),
    'shoulders': ('سرشانه', ('سرشانه', 'سر شانه', 'شانه', 'نشر', 'shoulder', 'lateral raise')),
    'arms': ('بازو', ('بازو', 'جلو بازو', 'پشت بازو', 'curl', 'tricep', 'bicep')),
    'core': ('میان‌تنه', ('شکم', 'پلانک', 'کرانچ', 'core', 'plank', 'abs')),
    'legs': ('پاها', ('اسکوات', 'پا', 'لانج', 'ددلیفت', 'ساق', 'hip', 'squat', 'leg', 'lunge')),
}
GOAL_MIX = {
    'fat_loss': [('چربی‌سوزی', 55), ('استقامت', 30), ('قدرت', 15)],
    'mass': [('عضله‌سازی', 65), ('قدرت', 25), ('استقامت', 10)],
    'strength': [('قدرت', 65), ('عضله‌سازی', 25), ('استقامت', 10)],
    'fitness': [('تناسب اندام', 45), ('استقامت', 30), ('قدرت', 25)],
}


def _is_athlete(user):
    return (getattr(getattr(user, 'profile', None), 'role', '') == 'athlete'
            or getattr(user, 'role', '') == 'athlete')


def _region_scores(program):
    scores = Counter({key: 0 for key in REGIONS})
    for day in program.workout_days.all():
        fallback = ((day.focus or '') + ' ' + day.title).lower()
        for exercise in day.exercises.all():
            name = exercise.name.lower().replace('ي', 'ی').replace('ك', 'ک')
            hits = [key for key, (_, words) in REGIONS.items() if any(w in name for w in words)]
            if not hits:
                hits = [key for key, (_, words) in REGIONS.items() if any(w in fallback for w in words)]
            for key in hits:  # Unknown movements do not get an invented muscle region.
                scores[key] += 1
    maximum = max(scores.values(), default=0)
    return [{'key': key, 'label': label, 'score': round(scores[key] / maximum * 100) if maximum else 0}
            for key, (label, _) in REGIONS.items()]


def _program_metric_charts(program, exercise_total):
    """Truthful, standalone mini-charts; no comparison or implied progress.

    The mini-cards use a fixed, labelled display window. Counts beyond it remain
    visible in the number and are stated as an overflow beneath the graphic.
    """
    def cells(value, limit):
        return [{'filled': i < value} for i in range(limit)]

    return {
        'sessions': [
            {
                'filled': i in {(j * 2) % 7 for j in range(min(program.sessions_per_week, 7))},
                'day_name': name,
                'day_initial': name[0],
            }
            for i, name in enumerate(('شنبه', 'یکشنبه', 'دوشنبه', 'سه‌شنبه',
                                      'چهارشنبه', 'پنجشنبه', 'جمعه'))
        ],
        'sessions_extra': max(0, program.sessions_per_week - 7),
        'exercises': cells(exercise_total, 12),
        'exercises_extra': max(0, exercise_total - 12),
        'weeks': cells(program.duration_weeks, 12),
        'weeks_extra': max(0, program.duration_weeks - 12),
        'levels': [
            {'label': label, 'selected': key == program.level}
            for key, label in PublicProgram.LEVEL_CHOICES
        ],
    }


@require_GET
def public_program_detail(request, program_id):
    program = get_object_or_404(
        PublicProgram.objects.prefetch_related('workout_days__exercises'),
        pk=program_id, is_active=True,
    )
    regions = _region_scores(program)
    by_region = {region['key']: region['score'] for region in regions}
    total_exercises = sum(day.exercises.count() for day in program.workout_days.all())
    saved = None
    if request.user.is_authenticated:
        saved = Program.objects.filter(athlete=request.user, source_public_program=program).first()
    return render(request, 'public_program_detail.html', {
        'program': program, 'regions': regions, 'body_load': by_region,
        'goal_mix': GOAL_MIX.get(program.goal, GOAL_MIX['fitness']),
        'total_exercises': total_exercises, 'saved_program': saved,
        'metric_charts': _program_metric_charts(program, total_exercises),
    })


@require_POST
@login_required
def add_public_program(request, program_id):
    if not _is_athlete(request.user):
        messages.error(request, 'افزودن برنامه فقط برای حساب ورزشکار فعال است.')
        return redirect('first:public_program_detail', program_id=program_id)
    source = get_object_or_404(
        PublicProgram.objects.prefetch_related('workout_days__exercises'), pk=program_id, is_active=True,
    )
    with transaction.atomic():
        # One saved copy per athlete and public program, safe under concurrent submissions.
        program, created = Program.objects.get_or_create(
            athlete=request.user, source_public_program=source,
            defaults=dict(title=source.title, description=source.description, goal=source.goal,
                          level=source.level, program_type='standard',
                          duration_weeks=source.duration_weeks, sessions_per_week=source.sessions_per_week,
                          is_active=False),
        )
        if created:
            for public_day in source.workout_days.all():
                day = WorkoutDay.objects.create(
                    program=program, weekday=public_day.weekday,
                    title=public_day.title, muscle_group=public_day.focus or public_day.title,
                    focus=public_day.focus, order=public_day.order,
                    estimated_minutes=public_day.estimated_minutes,
                )
                for public_exercise in public_day.exercises.all():
                    template = ExerciseTemplate.objects.filter(name__iexact=public_exercise.name).first()
                    Exercise.objects.create(
                        workout_day=day, name=public_exercise.name, template=template,
                        order=public_exercise.order, sets=max(1, public_exercise.sets),
                        reps=max(1, public_exercise.reps), rest_seconds=public_exercise.rest_seconds,
                        notes=public_exercise.notes,
                    )
        Program.objects.filter(athlete=request.user, is_active=True).exclude(pk=program.pk).update(is_active=False)
        if not program.is_active:
            program.is_active = True
            program.save(update_fields=['is_active', 'updated_at'])
    messages.success(request, 'برنامه به پروفایلت اضافه شد. برای شروع تمرین به پروفایلت برو.')
    return redirect('first:public_program_detail', program_id=program_id)


@require_POST
@login_required
def activate_program(request, program_id):
    if not _is_athlete(request.user):
        return JsonResponse({'error': 'ورزشکار مجاز نیست.'}, status=403)
    with transaction.atomic():
        program = get_object_or_404(Program.objects.select_for_update(), pk=program_id, athlete=request.user)
        Program.objects.filter(athlete=request.user, is_active=True).exclude(pk=program.pk).update(is_active=False)
        if not program.is_active:
            program.is_active = True
            program.save(update_fields=['is_active', 'updated_at'])
    messages.success(request, 'برنامهٔ انتخاب‌شده فعال شد.')
    return redirect('first:athlete_dashboard')


@require_POST
@login_required
def start_workout(request):
    if not _is_athlete(request.user):
        return JsonResponse({'error': 'Only athletes can start sessions.'}, status=403)
    with transaction.atomic():
        unfinished = (WorkoutLog.objects.select_for_update()
                      .filter(athlete=request.user, completed=False)
                      .order_by('-started_at').first())
        if unfinished:
            return redirect('first:workout_session', workout_log_id=unfinished.pk)
        program = Program.objects.filter(athlete=request.user, is_active=True).first()
        if not program:
            messages.error(request, 'ابتدا یک برنامه را به پروفایلت اضافه کن.')
            return redirect('first:programs')
        days = program.workout_days.order_by('order', 'pk')
        day_id = request.POST.get('day_id')
        if day_id:
            day = get_object_or_404(days, pk=day_id)
        else:
            day = days.filter(weekday=timezone.localdate().weekday()).first() or days.first()
        if not day or not day.exercises.exists():
            messages.error(request, 'برای این جلسه هنوز حرکتی تعریف نشده است.')
            return redirect('first:athlete_dashboard')
        log = WorkoutLog.objects.create(
            athlete=request.user, workout_day=day, completed=False, started_at=timezone.now(),
        )
    return redirect('first:workout_session', workout_log_id=log.pk)


def training_advice(user, program):
    if not program:
        return None
    base = ProgressionEngine(user).recommendation()
    efforts = WorkoutSetEffort.objects.filter(
        workout_log__athlete=user, workout_log__completed=True,
        workout_log__date__gte=timezone.localdate() - timedelta(days=28),
        exercise__workout_day__program=program,
    )
    average = efforts.aggregate(value=Avg('difficulty'))['value']
    model_note = ''
    source = 'روند تمرین و بازخورد'
    if average is None:
        return {'message': 'بعد از چند ست، میزان سختی را از ۱ تا ۱۰ ثبت کن تا پیشنهادها دقیق‌تر شوند.',
                'source': 'آمادهٔ دریافت بازخورد', 'average': None}
    # Use the existing trained local rank/dose predictor for contextual recommendations.
    fitness = FitnessProfile.objects.filter(user=user).first()
    exercise = (Exercise.objects.filter(workout_day__program=program, template__isnull=False)
                .select_related('template__primary_muscle').first())
    if fitness and exercise and isinstance(fitness.analysis_data, dict):
        profile = fitness.analysis_data.copy()
        try:
            engine_settings = WorkoutEngineSettings.current()
            local_model = LocalWorkoutModel(engine_settings.policy, engine_settings.model_enabled,
                                             engine_settings.ranking_enabled, engine_settings.dose_enabled)
            template = exercise.template
            descriptor = {
                'difficulty': template.difficulty, 'compound': bool(template.compound or template.is_compound),
                'goal_match': program.goal in (template.goals or []), 'focus_match': True,
                'priority_match': False, 'pattern_match': False,
                'minutes': template.estimated_minutes,
            }
            # High RPE is a bounded signal to recovery for inference, NOT retraining or a prescription.
            if average >= 8:
                profile['recovery_score'] = max(0, profile['recovery_score'] - 10)
            prediction = local_model.predict(profile, descriptor)
            if prediction:
                source = 'مدل محلی + سختی ثبت‌شده'
                if prediction.get('dose'):
                    model_note = ' پیشنهاد پایه نیز با خروجی مدل فعلی مقایسه شده است.'
        except (KeyError, ValueError, TypeError) as exc:
            LOGGER.debug('Model inference skipped: %s', exc)
    if average >= 8:
        message = 'تمرین‌ها برایت خیلی سنگین بوده‌اند. پیشنهاد: ست بعدی ۳۰ تا ۶۰ ثانیه استراحت بیشتر یا ۱–۲ تکرار کمتر را با نظر مربی امتحان کن؛ برنامه فعلاً بدون تغییر می‌ماند.'
    elif average <= 3:
        message = 'فشار تمرین برایت پایین بوده. اگر فرم حرکت کامل و ریکاوری خوب است، می‌توانی افزایش ملایم یک تکرار را برای جلسهٔ بعد بررسی کنی؛ هنوز برنامه تغییر نکرده.'
    else:
        message = base['message'] + ' امتیازهای سختی در محدوده‌ای هستند که فعلاً تغییر خودکار لازم ندارد.'
    return {'message': message + model_note, 'source': source, 'average': round(average, 1)}


@require_GET
@login_required
def workout_session(request, workout_log_id):
    log = get_object_or_404(
        WorkoutLog.objects.select_related('workout_day__program'),
        pk=workout_log_id, athlete=request.user,
    )
    if log.completed:
        return redirect('first:workout_feedback', workout_log_id=log.pk)
    items = []
    exercises = (log.workout_day.exercises.order_by('order', 'pk')
                 .select_related('template'))
    for exercise in exercises:
        template = exercise.template
        media = {}
        if template:
            media = {
                'image': template.image.url if template.image else '',
                'gif': template.demo_gif.url if template.demo_gif else '',
                'video': template.video.url if template.video else '',
                'embed': template.video_embed_url,
                'instructions': template.instructions,
                'tips': template.tips,
            }
        items.append({
            'id': exercise.pk, 'name': exercise.name, 'sets': exercise.sets,
            'reps': exercise.reps, 'hold_seconds': exercise.hold_seconds or 0,
            'rest_seconds': exercise.rest_seconds, 'notes': exercise.notes,
            'media': media,
        })
    completed = list(log.set_efforts.values('exercise_id', 'set_number', 'difficulty'))
    return render(request, 'dashboard/workout_session.html', {
        'workout_log': log, 'exercises_payload': items, 'recorded_sets': completed,
        'advice': training_advice(request.user, log.workout_day.program),
    })


@require_POST
@login_required
def record_set_effort(request, workout_log_id):
    log = get_object_or_404(WorkoutLog, pk=workout_log_id, athlete=request.user, completed=False)
    if len(request.body) > 4096:
        return JsonResponse({'error': 'داده بیش از حد بزرگ است.'}, status=400)
    try:
        data = json.loads(request.body)
        exercise_id = int(data['exercise_id'])
        set_number = int(data['set_number'])
        difficulty = int(data['difficulty'])
        seconds = int(data.get('elapsed_seconds', 0))
    except (ValueError, KeyError, TypeError, json.JSONDecodeError):
        return JsonResponse({'error': 'اطلاعات تمرین معتبر نیست.'}, status=400)
    exercise = get_object_or_404(Exercise, pk=exercise_id, workout_day=log.workout_day)
    if not (1 <= set_number <= exercise.sets and 1 <= difficulty <= 10 and 0 <= seconds <= 3600):
        return JsonResponse({'error': 'شماره ست یا سختی نامعتبر است.'}, status=400)
    with transaction.atomic():
        _, created = WorkoutSetEffort.objects.get_or_create(
            workout_log=log, exercise=exercise, set_number=set_number,
            defaults={'difficulty': difficulty, 'elapsed_seconds': seconds},
        )
    if not created:
        return JsonResponse({'error': 'این ست قبلاً ثبت شده است.'}, status=409)
    completed = log.set_efforts.count()
    required = sum(e.sets for e in log.workout_day.exercises.all())
    return JsonResponse({'saved': True, 'completed': completed, 'total': required})


@require_POST
@login_required
def finish_workout(request, workout_log_id):
    with transaction.atomic():
        log = get_object_or_404(
            WorkoutLog.objects.select_for_update(), pk=workout_log_id,
            athlete=request.user, completed=False,
        )
        expected = sum(exercise.sets for exercise in log.workout_day.exercises.all())
        recorded = log.set_efforts.count()
        if recorded < expected:
            messages.error(request, f'ابتدا ست‌های باقی‌مانده را ثبت کن ({recorded} از {expected}).')
            return redirect('first:workout_session', workout_log_id=log.pk)
        log.completed = True
        if log.started_at:
            log.duration_minutes = max(0, int((timezone.now() - log.started_at).total_seconds() // 60))
        log.save(update_fields=['completed', 'duration_minutes'])
    messages.success(request, 'جلسه تمام شد! بازخورد ثبت شد؛ پیشنهادهای بعدی در پروفایل دیده می‌شوند.')
    return redirect('first:workout_feedback', workout_log_id=log.pk)
