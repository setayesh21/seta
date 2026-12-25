from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.http import FileResponse
from pathlib import Path
import json
import shutil

from .local_forms import ExerciseTemplateForm, EngineSettingsForm
from .models import AdminProfile, ExerciseTemplate, WorkoutEngineSettings, Equipment, Muscle, Restriction, MovementPattern
from .smart_engine.ml_model import LocalWorkoutModel, MODEL_PATH
from .smart_engine.training import DATA_DIR, train
from .smart_engine.policy import default_policy


def require_exercise_admin(user):
    profile = AdminProfile.objects.filter(user=user).first()
    if not user.is_staff:
        raise PermissionDenied
    if not user.is_superuser and (
        profile is None or profile.role not in ('senior', 'programs')
    ):
        raise PermissionDenied


@login_required
def exercise_library(request):
    require_exercise_admin(request.user)
    query = request.GET.get('q', '').strip()
    exercises = ExerciseTemplate.objects.select_related('primary_muscle').prefetch_related('equipment').order_by('name')
    if query:
        exercises = exercises.filter(Q(name__icontains=query) | Q(primary_muscle__name__icontains=query))
    return render(request, 'dashboard/exercise_library.html', {
        'exercises': exercises, 'query': query, 'model_ready': bool(LocalWorkoutModel().data),
        'media_missing': sum(not exercise.has_instructional_media for exercise in exercises),
    })


@login_required
def exercise_edit(request, exercise_id=None):
    require_exercise_admin(request.user)
    instance = get_object_or_404(ExerciseTemplate, pk=exercise_id) if exercise_id else None
    form = ExerciseTemplateForm(request.POST or None, request.FILES or None, instance=instance)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'حرکت ذخیره شد و برای برنامه‌های بعدی قابل استفاده است.')
        return redirect('first:exercise_library')
    return render(request, 'dashboard/exercise_edit.html', {'form': form, 'exercise': instance})


@login_required
@require_POST
def exercise_toggle(request, exercise_id):
    require_exercise_admin(request.user)
    exercise = get_object_or_404(ExerciseTemplate, pk=exercise_id)
    exercise.is_active = not exercise.is_active
    try:
        exercise.full_clean()
    except Exception as error:
        from django.core.exceptions import ValidationError
        if not isinstance(error, ValidationError):
            raise
        messages.error(request, ' '.join(error.messages))
        return redirect('first:exercise_edit', exercise_id=exercise_id)
    exercise.save(update_fields=['is_active'])
    return redirect('first:exercise_library')


@login_required
def engine_controls(request):
    require_exercise_admin(request.user)
    settings = WorkoutEngineSettings.current()
    form = EngineSettingsForm(request.POST if request.method == 'POST' and request.POST.get('action') == 'save' else None, instance=settings)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'save' and form.is_valid():
            form.save()
            messages.success(request, 'تنظیمات ذخیره شد. تغییر قواعد آموزشی تا بازآموزی مدل با مسیر قواعد اجرا می‌شود.')
            return redirect('first:engine_controls')
        elif action == 'train':
            try:
                if MODEL_PATH.exists():
                    shutil.copyfile(MODEL_PATH, MODEL_PATH.with_name('workout_model.previous.json'))
                report = train(policy=settings.policy)
                messages.success(request, 'بازآموزی انجام شد. انتخاب حرکت: ' + ('فعال' if report['enabled']['rank'] else 'آزمون رد شد')
                                 + '؛ پیشنهاد ست و تکرار: ' + ('فعال' if report['enabled']['dose'] else 'آزمون رد شد'))
            except ImportError:
                messages.error(request, 'برای بازآموزی، وابستگی‌های requirements-training.txt را در محیط اجرای سایت نصب کنید. مدل فعلی قابل استفاده است.')
            return redirect('first:engine_controls')
        elif action == 'reset':
            settings.policy = default_policy()
            settings.save()
            return redirect('first:engine_controls')
    report = {}
    report_file = DATA_DIR / 'training_report.json'
    if report_file.exists():
        try:
            report = json.loads(report_file.read_text(encoding='utf-8'))
        except (ValueError, OSError):
            pass
    model = LocalWorkoutModel(settings.policy, settings.model_enabled, settings.ranking_enabled, settings.dose_enabled)
    return render(request, 'dashboard/engine_controls.html', {
        'form': form, 'settings': settings, 'report': report, 'model_ready': bool(model.data),
        'fallback_reason': model.fallback_reason,
    })


@login_required
def engine_download(request, artifact):
    require_exercise_admin(request.user)
    files = {'model': 'workout_model.json', 'report': 'training_report.json', 'catalog': 'exercise_features.json',
             'samples': 'training_samples.jsonl', 'sources': 'provenance.json'}
    if artifact not in files:
        raise PermissionDenied
    path = DATA_DIR / files[artifact]
    if not path.exists():
        from django.http import Http404
        raise Http404
    return FileResponse(path.open('rb'), as_attachment=True, filename=path.name)


@login_required
def exercise_taxonomy(request):
    require_exercise_admin(request.user)
    from django.forms import modelform_factory
    kind = request.GET.get('kind', 'muscle')
    models = {'muscle': Muscle, 'equipment': Equipment, 'restriction': Restriction, 'pattern': MovementPattern}
    if kind not in models:
        raise PermissionDenied
    model = models[kind]
    instance = get_object_or_404(model, pk=request.GET['id']) if request.GET.get('id') else None
    fields = ['name', 'slug'] + (['description'] if kind in ('muscle', 'restriction') else [])
    form_class = modelform_factory(model, fields=fields, labels={'name':'نام', 'slug':'شناسه انگلیسی', 'description':'توضیح'})
    form = form_class(request.POST or None, instance=instance)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect(request.path + '?kind=' + kind)
    return render(request, 'dashboard/exercise_taxonomy.html', {'form': form, 'items': model.objects.order_by('name'), 'kind': kind})
