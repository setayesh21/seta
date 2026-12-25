from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.mail import send_mail
from django.core.cache import cache
from django.contrib.auth.hashers import make_password, check_password
from django.conf import settings as dj_settings
from django.utils import timezone
from django.db.models import Q
from django.views.decorators.clickjacking import xframe_options_sameorigin
from django.http import JsonResponse, FileResponse, Http404
import json
import re
import logging
import hashlib
from django.core.exceptions import ValidationError
from django.db import transaction
from .local_forms import AssessmentForm


from .forms import (
    SignupForm,
    AthleteProfileForm,
    ExpertProfileForm,
    ExpertVerificationForm,
)
from .models import (
    Profile,
    AthleteProfile,
    ExpertProfile,
    PasswordResetCode,
    Assessment,
    FitnessProfile,
    Program,
    WorkoutLog,
    ProgressEntry,
    CoachingRequest,
    AdminProfile,
    Article,
    SiteCustomization,
    PublicProgram,
    PublicWorkoutDay,
    PublicExercise,

)
from .smart_engine.workout_generator import WorkoutGenerator
from django.db.models import Q, Count

User = get_user_model()


# ==========================================
# HOME & AUTHENTICATION
# ==========================================
from django.utils import timezone
from .models import Article, ExpertProfile, Program, WorkoutLog

@xframe_options_sameorigin
def home(request):

    context = {
        'public_programs': PublicProgram.objects.filter(is_active=True)[:3],
        'articles': Article.objects.order_by('-published_at')[:3],
        'featured_experts': list(
    ExpertProfile.objects.select_related('user').filter(
                is_featured=True
            )[:4]
        ) or list(
            ExpertProfile.objects.select_related('user')[:4]
        ),
        'is_personalized': False,
    }

    if request.user.is_authenticated:

        profile = getattr(request.user, 'profile', None)

        if profile and profile.role == 'athlete':

            user = request.user

            programs_qs = Program.objects.filter(
                athlete=user, is_active=True
            ).order_by('-id')

            my_programs = programs_qs[:3]
            active_program = programs_qs.first()

            weekly_progress_percent = 0
            completed_count = WorkoutLog.objects.filter(athlete=user).count()

            if active_program:
                total_planned = active_program.workout_days.count()

                week_start = timezone.now().date() - timezone.timedelta(
                    days=timezone.now().weekday()
                )

                done_this_week = WorkoutLog.objects.filter(
                    athlete=user, date__gte=week_start,
                ).count()

                if total_planned > 0:
                    weekly_progress_percent = min(
                        round((done_this_week / total_planned) * 100), 100
                    )

            session_minutes = 45
            total_minutes = completed_count * session_minutes

            context.update({
                'is_personalized': True,
                'my_programs': my_programs,
                'weekly_progress_percent': weekly_progress_percent,
                'completed_count': completed_count,
                'total_hours': total_minutes // 60,
                'total_minutes_remainder': total_minutes % 60,
            })

    return render(request, 'index.html', context)


def signup_view(request):

    if request.user.is_authenticated:
        return redirect('first:profile_setup')

    if request.method == 'POST':

        form = SignupForm(request.POST)

        if form.is_valid():

            user = form.save()

            login(request, user)

            messages.success(
                request,
                'ثبت‌نام با موفقیت انجام شد.'
            )

            if user.profile.role == 'expert':
                return redirect('first:home')

            return redirect('first:home')

    else:
        form = SignupForm()

    return render(
        request,
        'accounts/signup.html',
        {
            'form': form
        }
    )


def logout_view(request):
    if request.method == 'POST':
        logout(request)
    return redirect('first:home')


def show_all(request, category):
    if category == 'programs':
        title = 'همه برنامه‌ها'
        description = 'برنامه مناسب هدفت را پیدا کن.'
        items = [
            {'title': 'افزایش قدرت', 'description': 'برنامه تمرینی برای افزایش قدرت و عملکرد.', 'image': 'images/program-1.webp'},
            {'title': 'عضله‌سازی', 'description': 'برنامه مناسب برای افزایش حجم عضلات.', 'image': 'images/program-2.webp'},
            {'title': 'کاهش وزن', 'description': 'برنامه مناسب برای چربی‌سوزی و کاهش وزن.', 'image': 'images/program-3.webp'},
            {'title': 'تناسب اندام', 'description': 'برنامه‌ای برای رسیدن به فرم بدنی بهتر.', 'image': 'images/program-4.webp'},
        ]
    elif category == 'experts':
        title = 'همه متخصصان'
        description = 'متخصص مناسب خودت را پیدا کن.'
        items = [
            {'title': 'مربی بدنسازی', 'description': 'برنامه تمرینی و پیگیری پیشرفت.', 'image': 'images/expert-1.webp'},
            {'title': 'متخصص تغذیه', 'description': 'برنامه غذایی متناسب با شرایط شما.', 'image': 'images/expert-2.webp'},
            {'title': 'مربی فیتنس', 'description': 'تمرینات تخصصی برای تناسب اندام.', 'image': 'images/expert-3.webp'},
            {'title': 'مربی یوگا', 'description': 'تمرینات تخصصی برای یوگا.', 'image': 'images/expert-4.webp'},
        ]
    elif category == 'expert-videos':
        title = 'ویدئوهای متخصصان'
        description = 'ویدئوهای متخصصان MyFit را ببین.'
        items = [
            {'title': 'مربی بدنسازی', 'description': 'ویدئوی معرفی متخصص', 'image': 'images/expert-video-1.webp', 'video': 'videos/expert-1.mp4'},
            {'title': 'متخصص تغذیه', 'description': 'ویدئوی معرفی متخصص', 'image': 'images/expert-video-2.webp', 'video': 'videos/expert-2.mp4'},
            {'title': 'مربی فیتنس', 'description': 'ویدئوی معرفی متخصص', 'image': 'images/expert-video-3.webp', 'video': 'videos/expert-3.mp4'},
        ]
    elif category == 'articles':
        title = 'همه مقالات'
        description = 'مطالب آموزشی و کاربردی MyFit.'
        items = [
            {'title': 'چطور یک برنامه تمرینی مناسب انتخاب کنیم؟', 'description': 'نکات مهم برای انتخاب برنامه متناسب با هدف.', 'image': 'images/article-1.webp'},
            {'title': 'اهمیت تغذیه در پیشرفت ورزشی', 'description': 'چطور تغذیه مناسب به پیشرفت کمک می‌کند؟', 'image': 'images/article-2.webp'},
            {'title': 'چطور پیشرفت خود را ثبت کنیم؟', 'description': 'ثبت رکوردها و بررسی روند پیشرفت.', 'image': 'images/article-3.webp'},
        ]
    else:
        return redirect('first:home')

    context = {
        'category': category,
        'title': title,
        'description': description,
        'items': items,
    }
    return render(request, 'show_all.html', context)


# ==========================================
# EXPERT SETUP & VERIFICATION
# ==========================================

from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .forms import (
    AthleteProfileForm,
    ExpertProfileForm,
    ExpertVerificationForm,
)

from .models import (
    AthleteProfile,
    ExpertProfile,
    ExpertVerification,
)


@login_required
def profile_setup_view(request):

    role = request.user.profile.role

    # -----------------------------
    # ورزشکار
    # -----------------------------
    if role == 'athlete':

        if AthleteProfile.objects.filter(
            user=request.user
        ).exists():
            return redirect('first:home')

        if request.method == 'POST':

            form = AthleteProfileForm(request.POST)

            if form.is_valid():

                profile = form.save(commit=False)
                profile.user = request.user
                profile.save()

                messages.success(
                    request,
                    'پروفایلت با موفقیت تکمیل شد.'
                )

                return redirect('first:home')

        else:
            form = AthleteProfileForm()

        return render(
            request,
            'accounts/profile_setup.html',
            {
                'form': form,
                'role': role,
            }
        )

    # -----------------------------
    # متخصص
    # -----------------------------
    if role == 'expert':

        verification = ExpertVerification.objects.filter(
            expert=request.user
        ).first()

        expert_profile = ExpertProfile.objects.filter(
            user=request.user
        ).first()

        # اگر قبلاً درخواست ارسال شده،
        # دوباره فرم ثبت اولیه را نشان نده
        if verification and verification.status == 'pending':
            return redirect(
                'first:expert_verification_status'
            )

        if verification and verification.status == 'approved':
            return redirect(
                'first:expert_dashboard'
            )

        if request.method == 'POST':

            profile_form = ExpertProfileForm(
                request.POST,
                request.FILES,
                instance=expert_profile,
            )

            verification_form = ExpertVerificationForm(
                request.POST,
                request.FILES,
                instance=verification,
            )

            if (
                profile_form.is_valid()
                and verification_form.is_valid()
            ):

                # -----------------------------
                # ذخیره اطلاعات متخصص
                # -----------------------------
                expert_profile = profile_form.save(
                    commit=False
                )

                expert_profile.user = request.user
                expert_profile.save()

                # -----------------------------
                # ذخیره مدارک احراز
                # -----------------------------
                verification = verification_form.save(
                    commit=False
                )

                verification.expert = request.user

                # درخواست جدید
                verification.status = 'pending'

                # اگر قبلاً رد شده بود،
                # اطلاعات بررسی قبلی پاک شود
                verification.rejection_reason = ''
                verification.reviewed_by = None
                verification.reviewed_at = None

                verification.save()

                messages.success(
                    request,
                    'اطلاعات و مدارکت با موفقیت ارسال شد و درخواستت در انتظار بررسی ادمین قرار گرفت.'
                )

                return redirect(
                    'first:expert_verification_status'
                )

        else:

            profile_form = ExpertProfileForm(
                instance=expert_profile
            )

            verification_form = ExpertVerificationForm(
                instance=verification
            )

        return render(
            request,
            'accounts/profile_setup.html',
            {
                'profile_form': profile_form,
                'verification_form': verification_form,
                'role': role,
            }
        )

    # -----------------------------
    # نقش نامعتبر
    # -----------------------------
    return redirect('first:home')


# ==========================================
# PASSWORD RESET
# ==========================================

def _password_reset_rate_limited(request, action, email=''):
    # Cache keys contain hashes only; never store raw email addresses or IPs.
    remote_ip = request.META.get('REMOTE_ADDR', 'unknown')
    digest = hashlib.sha256(f'{remote_ip}:{email.lower()}'.encode()).hexdigest()
    key = f'password-reset:{action}:{digest}'
    if cache.add(key, 1, timeout=900):
        return False
    try:
        count = cache.incr(key)
    except ValueError:
        cache.set(key, 1, timeout=900)
        return False
    return count > (3 if action == 'request' else 10)


def forgot_password_view(request):
    if request.method == 'POST':
        email = (request.POST.get("email") or "").strip()
        request.session['reset_email'] = email

        if _password_reset_rate_limited(request, 'request'):
            messages.success(request, 'اگه این ایمیل تو سیستم ثبت شده باشه، کد براش ارسال شد.')
            return redirect('first:reset_password')

        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            user = None

        if user:
            code = PasswordResetCode.generate_code()
            PasswordResetCode.objects.filter(user=user, is_used=False).update(is_used=True)
            PasswordResetCode.objects.create(user=user, code=make_password(code))
            send_mail(
                subject='کد بازیابی رمز عبور MyFit',
                message=f'کد بازیابی رمز عبورت: {code}\\nاین کد تا ۱۰ دقیقه معتبره.',
                from_email=dj_settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
            )

        messages.success(request, 'اگه این ایمیل تو سیستم ثبت شده باشه، کد براش ارسال شد.')
        return redirect('first:reset_password')

    return render(request, 'accounts/forgot_password.html')


def reset_password_view(request):
    email = request.session.get('reset_email')
    if email is None:
        return redirect('first:forgot_password')

    if request.method == 'POST':
        if _password_reset_rate_limited(request, 'verify', email):
            messages.error(request, 'تعداد تلاش‌ها زیاد است. ۱۵ دقیقه دیگر دوباره امتحان کن.')
            return render(request, 'accounts/reset_password.html')

        entered_code = request.POST.get('code', '').strip()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')

        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            user = None

        reset_code = None
        if user and entered_code:
            candidates = PasswordResetCode.objects.filter(
                user=user,
                is_used=False,
                created_at__gte=timezone.now() - timezone.timedelta(minutes=10),
            ).order_by('-created_at')
            reset_code = next(
                (candidate for candidate in candidates if check_password(entered_code, candidate.code)),
                None,
            )

        if reset_code is None:
            messages.error(request, 'کد وارد شده اشتباه یا منقضی شده است.')
            return render(request, 'accounts/reset_password.html')

        if password1 != password2:
            messages.error(request, 'رمزهای عبور یکسان نیستند.')
            return render(request, 'accounts/reset_password.html')

        try:
            validate_password(password1, user)
        except ValidationError as error:
            messages.error(request, ' '.join(error.messages))
            return render(request, 'accounts/reset_password.html')

        user.set_password(password1)
        user.save(update_fields=['password'])
        PasswordResetCode.objects.filter(user=user, is_used=False).update(is_used=True)

        del request.session['reset_email']
        messages.success(request, 'رمز عبورت با موفقیت عوض شد.')
        return redirect('first:login')

    return render(request, 'accounts/reset_password.html')


# ==========================================
# DASHBOARDS
# ==========================================

@login_required
def athlete_dashboard_view(request):
    user = request.user
    active_program = Program.objects.filter(athlete=user, is_active=True).first()
    today_weekday = timezone.now().weekday()

    today_workout = None
    exercises = []

    if active_program:
        today_workout = active_program.workout_days.filter(weekday=today_weekday).first()
        if today_workout:
            exercises = today_workout.exercises.all()

    completed_count = WorkoutLog.objects.filter(athlete=user, completed=True).count()
    progress_entries = ProgressEntry.objects.filter(athlete=user).order_by('date')

    latest_weight = progress_entries.last().weight if progress_entries else None
    first_weight = progress_entries.first().weight if progress_entries else None

    weight_change = None
    if latest_weight is not None and first_weight is not None:
        weight_change = latest_weight - first_weight

    streak = 0
    check_date = timezone.now().date()
    while WorkoutLog.objects.filter(athlete=user, date=check_date, completed=True).exists():
        streak += 1
        check_date -= timezone.timedelta(days=1)

    expert = active_program.expert if active_program else None
    weekly_progress_percent = 0

    if active_program:
        total_planned = active_program.workout_days.count()
        week_start = timezone.now().date() - timezone.timedelta(days=timezone.now().weekday())
        done_this_week = WorkoutLog.objects.filter(athlete=user, date__gte=week_start, completed=True).count()

        if total_planned > 0:
            weekly_progress_percent = min(round((done_this_week / total_planned) * 100), 100)

    
    active_workout_log = WorkoutLog.objects.filter(
        athlete=user,
        completed=False,
    ).order_by('-started_at').first()
            

    from .program_flow import training_advice
    saved_programs = Program.objects.filter(athlete=user).order_by('-is_active', '-created_at')
    recommendation = training_advice(user, active_program) if active_program else None

    context = {
        'saved_programs': saved_programs,
        'training_advice': recommendation,
        'weekly_progress_percent': weekly_progress_percent,
        'active_program': active_program,
        'today_workout': today_workout,
        'exercises': exercises,
        'completed_count': completed_count,
        'streak': streak,
        'latest_weight': latest_weight,
        'weight_change': weight_change,
        'progress_entries': progress_entries,
        'expert': expert,
        "active_workout_log": active_workout_log,
    }
    return render(request, 'dashboard/athlete_dashboard.html', context)


@login_required
def expert_dashboard_view(request):

    user = request.user

    if user.profile.role != 'expert':
        return redirect('first:home')

    verification = getattr(
        user,
        'expert_verification',
        None
    )

    if (
        not verification
        or verification.status != 'approved'
    ):
        return redirect(
            'first:expert_verification_status'
        )

    user = request.user
    active_programs = Program.objects.filter(expert=user, is_active=True)
    managed_athletes = User.objects.filter(assigned_programs__expert=user).distinct()    
    pending_requests = CoachingRequest.objects.filter(expert=user, status='pending').select_related('athlete')

    if request.method == 'POST':
        request_id = request.POST.get('request_id')
        action = request.POST.get('action')
        coaching_request = CoachingRequest.objects.filter(id=request_id, expert=user).first()

        if coaching_request:
            if action == 'accept':
                coaching_request.status = 'accepted'
                coaching_request.save()
                Program.objects.create(
                    athlete=coaching_request.athlete,
                    expert=user,
                    title='برنامه جدید',
                )
                messages.success(request, 'درخواست پذیرفته شد.')
            elif action == 'reject':
                coaching_request.status = 'rejected'
                coaching_request.save()
                messages.info(request, 'درخواست رد شد.')

        return redirect('first:expert_dashboard')

    context = {
        'active_programs': active_programs,
        'athlete_count': managed_athletes.count(),
        'managed_athletes': managed_athletes,
        'pending_requests': pending_requests,
    }
    return render(request, 'dashboard/expert_dashboard.html', context)


def is_staff_user(user):
    return user.is_authenticated and user.is_staff


def can_review_expert_verification(user):
    if not user.is_authenticated:
        return False
    return user.is_superuser or (
        user.is_staff
        and AdminProfile.objects.filter(
            user=user,
            role__in=('senior', 'experts'),
        ).exists()
    )


@user_passes_test(
    can_review_expert_verification,
    login_url='first:login'
)
def approve_expert_view(
    request,
    verification_id
):

    if request.method != 'POST':
        return redirect(
            'first:admin_dashboard'
        )

    verification = get_object_or_404(
        ExpertVerification,
        id=verification_id
    )

    verification.status = 'approved'

    verification.reviewed_by = request.user

    verification.reviewed_at = timezone.now()

    verification.rejection_reason = ''

    verification.save()

    messages.success(
        request,
        'متخصص با موفقیت تأیید شد.'
    )

    return redirect(
        'first:admin_dashboard'
    )

@user_passes_test(
    can_review_expert_verification,
    login_url='first:login'
)
def reject_expert_view(
    request,
    verification_id
):

    if request.method != 'POST':
        return redirect(
            'first:admin_dashboard'
        )

    verification = get_object_or_404(
        ExpertVerification,
        id=verification_id
    )

    reason = request.POST.get(
        'rejection_reason',
        ''
    ).strip()

    if not reason:

        messages.error(
            request,
            'دلیل رد درخواست را وارد کن.'
        )

        return redirect(
            'first:admin_dashboard'
        )

    verification.status = 'rejected'

    verification.reviewed_by = request.user

    verification.reviewed_at = timezone.now()

    verification.rejection_reason = reason

    verification.save()

    messages.info(
        request,
        'درخواست متخصص رد شد.'
    )

    return redirect(
        'first:admin_dashboard'
    )


def programs_view(request):
    # دریافت فیلتر هدف تمرینی از آدرس صفحه
    goal = request.GET.get('goal', 'all')

    # هدف‌های معتبر
    valid_goals = {
        'mass',
        'fat_loss',
        'strength',
        'fitness',
    }

    if goal not in valid_goals:
        goal = 'all'

    goal_titles = {
        'all': 'همه برنامه‌ها',
        'mass': 'برنامه‌های افزایش حجم',
        'fat_loss': 'برنامه‌های چربی‌سوزی',
        'strength': 'برنامه‌های افزایش قدرت',
        'fitness': 'برنامه‌های تناسب اندام',
    }

    programs = PublicProgram.objects.filter(
        is_active=True
    ).order_by('-created_at')

    if goal != 'all':
        programs = programs.filter(goal=goal)


    card_settings = [
        {
            'title': 'ساخت عضله',
            'category': 'muscle',
            'category_label': 'عضله‌سازی',
        },
        {
            'title': 'چربی‌سوزی اصولی',
            'category': 'fat-loss',
            'category_label': 'چربی‌سوزی',
        },
        {
            'title': 'قدرت بیشتر',
            'category': 'strength',
            'category_label': 'قدرت',
        },
        {
            'title': 'افزایش حجم',
            'category': 'volume',
            'category_label': 'افزایش حجم',
        },
        {
            'title': 'استقامت و عملکرد',
            'category': 'endurance',
            'category_label': 'استقامت',
        },
        {
            'title': 'شروع از صفر',
            'category': 'beginner',
            'category_label': 'مبتدی',
        },
        {
            'title': 'برنامه بانوان',
            'category': 'endurance',
            'category_label': 'ویژه بانوان',
        },
        {
            'title': 'برنامه ترکیبی',
            'category': 'beginner',
            'category_label': 'ترکیبی',
        },
    ]

    all_active_programs = PublicProgram.objects.filter(
        is_active=True
    )

    programs_by_title = {
        program.title: program
        for program in all_active_programs
    }

    program_cards = []

    for index, settings in enumerate(card_settings, start=1):
        program = programs_by_title.get(settings['title'])

        if program is None:
            continue


        if goal != 'all' and program.goal != goal:
            continue

        program_cards.append({
            'program': program,
            'card_number': index,
            'category': settings['category'],
            'category_label': settings['category_label'],
            'image_day': (
                f'images/programs/cards/program-{index:02d}-day.webp'
            ),
            'image_night': (
                f'images/programs/cards/program-{index:02d}-night.webp'
            ),
        })

    context = {
        'programs': programs,
        'program_cards': program_cards,
        'selected_goal': goal,
        'page_title': goal_titles[goal],
    }

    return render(request, 'programs.html', context)


def public_program_detail_view(request, program_id):
    program = get_object_or_404(
        PublicProgram.objects.prefetch_related(
            'workout_days__exercises'
        ),
        id=program_id,
        is_active=True,
    )

    print("PROGRAM ID:", program.id)
    print("PROGRAM TITLE:", program.title)
    print("WORKOUT DAYS:", list(
        program.workout_days.values_list('title', flat=True)
    ))

    return render(
        request,
        'public_program_detail.html',
        {'program': program},
    )


from django.db.models import Q
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import render, redirect, get_object_or_404

from .models import CoachingRequest


@user_passes_test(is_staff_user, login_url='first:login')
def admin_coaching_requests_view(request):

    query = request.GET.get('q', '').strip()
    status = request.GET.get('status', '').strip()

    requests_qs = (
        CoachingRequest.objects
        .select_related(
            'athlete',
            'expert',
        )
        .all()
        .order_by('-created_at')
    )

    # =========================
    # SEARCH
    # =========================

    if query:

        requests_qs = requests_qs.filter(
            Q(athlete__first_name__icontains=query) |
            Q(athlete__last_name__icontains=query) |
            Q(athlete__username__icontains=query) |
            Q(athlete__email__icontains=query) |
            Q(expert__first_name__icontains=query) |
            Q(expert__last_name__icontains=query) |
            Q(expert__username__icontains=query) |
            Q(expert__email__icontains=query)
        )

    # =========================
    # STATUS FILTER
    # =========================

    if status in ['pending', 'accepted', 'rejected']:
        requests_qs = requests_qs.filter(
            status=status
        )

    # =========================
    # STATS
    # =========================

    total_requests = CoachingRequest.objects.count()

    pending_requests = CoachingRequest.objects.filter(
        status='pending'
    ).count()

    accepted_requests = CoachingRequest.objects.filter(
        status='accepted'
    ).count()

    rejected_requests = CoachingRequest.objects.filter(
        status='rejected'
    ).count()

    context = {
        'coaching_requests': requests_qs,

        'total_requests': total_requests,
        'pending_requests': pending_requests,
        'accepted_requests': accepted_requests,
        'rejected_requests': rejected_requests,

        'query': query,
        'active_status': status,
    }

    return render(
        request,
        'dashboard/admin_coaching_requests.html',
        context
    )


@user_passes_test(is_staff_user, login_url='first:login')
def admin_coaching_request_action_view(
    request,
    request_id
):

    if request.method != 'POST':
        return redirect(
            'first:admin_coaching_requests'
        )

    coaching_request = get_object_or_404(
        CoachingRequest,
        id=request_id
    )

    action = request.POST.get('action')

    if action == 'accept':

        coaching_request.status = 'accepted'
        coaching_request.save(
            update_fields=['status', 'updated_at']
        )

        messages.success(
            request,
            'درخواست همکاری پذیرفته شد.'
        )

    elif action == 'reject':

        coaching_request.status = 'rejected'
        coaching_request.save(
            update_fields=['status', 'updated_at']
        )

        messages.info(
            request,
            'درخواست همکاری رد شد.'
        )

    elif action == 'pending':

        coaching_request.status = 'pending'
        coaching_request.save(
            update_fields=['status', 'updated_at']
        )

        messages.info(
            request,
            'درخواست به حالت در انتظار بازگردانده شد.'
        )

    return redirect(
        'first:admin_coaching_requests'
    )

from django.utils import timezone
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test

from .models import ExpertVerification


@user_passes_test(can_review_expert_verification, login_url='first:login')
def admin_expert_verification_action_view(request, verification_id):

    if request.method != 'POST':
        return redirect('first:admin_experts')

    verification = get_object_or_404(
        ExpertVerification,
        id=verification_id
    )

    action = request.POST.get('action')

    if action == 'approve':

        verification.status = 'approved'
        verification.reviewed_by = request.user
        verification.reviewed_at = timezone.now()
        verification.rejection_reason = ''

        verification.save(
            update_fields=[
                'status',
                'reviewed_by',
                'reviewed_at',
                'rejection_reason',
                'updated_at',
            ]
        )

        messages.success(
            request,
            'متخصص با موفقیت تأیید شد.'
        )

    elif action == 'reject':

        verification.status = 'rejected'
        verification.reviewed_by = request.user
        verification.reviewed_at = timezone.now()
        verification.rejection_reason = request.POST.get(
            'rejection_reason',
            ''
        ).strip()

        verification.save(
            update_fields=[
                'status',
                'reviewed_by',
                'reviewed_at',
                'rejection_reason',
                'updated_at',
            ]
        )

        messages.info(
            request,
            'درخواست متخصص رد شد.'
        )

    elif action == 'pending':

        verification.status = 'pending'
        verification.reviewed_by = None
        verification.reviewed_at = None
        verification.rejection_reason = ''

        verification.save(
            update_fields=[
                'status',
                'reviewed_by',
                'reviewed_at',
                'rejection_reason',
                'updated_at',
            ]
        )

        messages.info(
            request,
            'وضعیت متخصص به «در انتظار بررسی» برگشت.'
        )

    return redirect('first:admin_experts')    

# ==========================================
# EXPERTS PAGES
# ==========================================

def experts_list_view(request):
    experts = (ExpertProfile.objects.filter(
            user__expert_verification__status='approved')
        .select_related('user')
    )
    if request.user.is_authenticated:
        requested_expert_ids = list(
            CoachingRequest.objects.filter(
                athlete=request.user,
                status__in=['pending', 'accepted'],
            ).values_list('expert_id', flat=True)
        )

    return render(request, 'dashboard/experts_list.html', {
        'experts': experts,
        'requested_expert_ids': requested_expert_ids,
    })


@login_required
def request_coaching_view(request, expert_id):
    if request.user.profile.role != 'athlete':
        messages.error(request, 'فقط ورزشکارها می‌تونن درخواست بدن.')
        return redirect('first:experts_list')

    expert_user = User.objects.filter(id=expert_id, expert_profile__isnull=False).first()

    if not expert_user:
        messages.error(request, 'متخصص پیدا نشد.')
        return redirect('first:experts_list')

    already_requested = CoachingRequest.objects.filter(
        athlete=request.user,
        expert=expert_user,
        status__in=['pending', 'accepted'],
    ).exists()

    if already_requested:
        messages.info(request, 'قبلاً به این متخصص درخواست داده‌ای.')
    else:
        CoachingRequest.objects.create(athlete=request.user, expert=expert_user)
        messages.success(request, 'درخواستت ارسال شد.')

    return redirect('first:experts_list')


def experts_page_view(request):
    query = request.GET.get('q', '').strip()
    expert_type = request.GET.get('type', '')

    experts = ExpertProfile.objects.select_related('user').all()

    if query:
        experts = experts.filter(
            Q(user__first_name__icontains=query) |
            Q(user__username__icontains=query) |
            Q(bio__icontains=query)
        )

    if expert_type:
        experts = experts.filter(expert_type=expert_type)

    featured_experts = experts.filter(is_featured=True)[:4]
    all_experts = experts.order_by('-rating')

    context = {
        'featured_experts': featured_experts,
        'all_experts': all_experts,
        'total_count': all_experts.count(),
        'expert_types': ExpertProfile.EXPERT_TYPES,
        'query': query,
        'active_type': expert_type,
    }
    return render(request, 'experts_page.html', context)

def experts_all_view(request):
    query = request.GET.get('q', '').strip()
    expert_type = request.GET.get('type', '')

    experts = ExpertProfile.objects.select_related('user').all()

    if query:
        experts = experts.filter(
            Q(user__first_name__icontains=query) |
            Q(user__username__icontains=query) |
            Q(bio__icontains=query)
        )

    if expert_type:
        experts = experts.filter(expert_type=expert_type)

    experts = experts.order_by('-rating', '-created_at')

    return render(request, 'experts_all.html', {
        'experts': experts,
        'total_count': experts.count(),
        'expert_types': ExpertProfile.EXPERT_TYPES,
        'query': query,
        'active_type': expert_type,
    })


from django.shortcuts import get_object_or_404, render
from django.db.models import Count

from .models import ExpertProfile, ExpertVerification, CoachingRequest, Program


def expert_detail_view(request, expert_id):
    expert = get_object_or_404(
        ExpertProfile.objects.select_related('user'),
        user_id=expert_id,
    )

    verification = ExpertVerification.objects.filter(
        expert=expert.user,
        status='approved',
    ).first()

    programs = (
    Program.objects
    .filter(
        expert=expert.user,
        is_active=True,
    )
    .order_by('-created_at')
    )

    # Fallback for older databases/models where Program.status may not exist yet.
    try:
        programs = (
            Program.objects
            .filter(expert=expert.user, is_active=True, status='published')
            .order_by('-created_at')
        )
    except Exception:
        programs = (
            Program.objects
            .filter(expert=expert.user, is_active=True)
            .order_by('-created_at')
        )

    already_requested = False
    is_athlete = False

    if request.user.is_authenticated:
        try:
            is_athlete = request.user.profile.role == 'athlete'
        except Exception:
            is_athlete = False

        if is_athlete:
            already_requested = CoachingRequest.objects.filter(
                athlete=request.user,
                expert=expert.user,
                status__in=['pending', 'accepted'],
            ).exists()

    context = {
        'expert': expert,
        'verification': verification,
        'programs': programs,
        'program_count': programs.count(),
        'already_requested': already_requested,
        'is_athlete': is_athlete,
    }

    return render(request, 'expert_detail.html', context)



# ==========================================
# ASSESSMENT & SMART ENGINE
# ==========================================

@login_required
def assessment_view(request):
    instance = Assessment.objects.filter(user=request.user).first()
    return render(request, 'dashboard/assessment.html', {'form': AssessmentForm(instance=instance)})


@login_required
def submit_assessment_view(request):
    if request.method != 'POST':
        return redirect('first:assessment')

    data = request.POST.copy()
    data['goal'] = {'muscle_gain': 'muscle', 'bulk': 'mass', 'beginner_start': 'beginner'}.get(data.get('goal'), data.get('goal'))
    form = AssessmentForm(data, instance=Assessment.objects.filter(user=request.user).first())
    if not form.is_valid():
        return render(request, 'dashboard/assessment.html', {'form': form}, status=400)
    try:
        with transaction.atomic():
            assessment = form.save(commit=False)
            assessment.user = request.user
            assessment.save()
            form.save_m2m()
            WorkoutGenerator(assessment).generate()
    except ValidationError as error:
        form.add_error(None, ' '.join(error.messages))
        return render(request, 'dashboard/assessment.html', {'form': form}, status=400)
    except Exception:
        logging.getLogger(__name__).exception('Local workout generation failed for user %s', request.user.pk)
        form.add_error(None, 'ساخت برنامه انجام نشد؛ اطلاعات و برنامه قبلی محفوظ است. دوباره تلاش کنید.')
        return render(request, 'dashboard/assessment.html', {'form': form}, status=500)

    messages.success(request, 'ارزیابیت با موفقیت ثبت شد و برنامه هوشمندت ساخته شد.')
    return redirect('first:assessment_result')


@login_required
def assessment_result_view(request):
    try:
        fitness_profile = request.user.fitness_profile
    except FitnessProfile.DoesNotExist:
        messages.error(request, 'هنوز ارزیابی شما کامل نشده است.')
        return redirect('first:assessment')

    program = (
        Program.objects
        .filter(athlete=request.user, program_type='smart')
        .prefetch_related('workout_days__exercises__template')
        .order_by('-created_at')
        .first()
    )

    return render(request, 'dashboard/assessment_result.html', {
        'fitness_profile': fitness_profile,
        'program': program,
    })


# ==========================================
# ARTICLES SECTION (یک‌دست و بدون تداخل)
# ==========================================

def articles_view(request):
    category = request.GET.get('category', 'all')

    articles = Article.objects.filter(is_published=True)

    if category != 'all':
        articles = articles.filter(category=category)

    featured_article = (
        Article.objects
        .filter(is_published=True, is_featured=True)
        .order_by('-created_at')
        .first()
    )

    if featured_article:
        articles = articles.exclude(id=featured_article.id)

    return render(request, 'articles/articles.html', {
        'articles': articles,
        'featured_article': featured_article,
        'active_category': category,
    })


def article_detail_view(request, article_id=None):
    """
    نمایش صفحه جامع مقالات
    پارامتر article_id اختیاری است تا هم بدون ورودی و هم با ورودی کار کند
    """
    return render(request, 'articles/article_detail.html')


@login_required
def profile_edit_view(request):

    user = request.user

    if request.method == "POST":

        form = ProfileEditForm(
            request.POST,
            request.FILES,
            instance=user
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "پروفایل با موفقیت به‌روزرسانی شد."
            )

            return redirect("first:profile_edit")

    else:

        form = ProfileEditForm(
            instance=user
        )

    return render(
        request,
        "accounts/profile_edit.html",
        {
            "form": form,
        }
    )    


@login_required
def expert_verification_status_view(request):

    if request.user.profile.role != 'expert':
        return redirect('first:home')

    verification = getattr(
        request.user,
        'expert_verification',
        None
    )

    if not verification:
        return redirect(
            'first:profile_setup'
        )

    return render(
        request,
        'accounts/expert_verification_status.html',
        {
            'verification': verification
        }
    )

def experts_list_view(request):

    experts = (
        ExpertProfile.objects
        .filter(
            user__expert_verification__status='approved'
        )
        .select_related('user')
    )

    requested_expert_ids = []

    if request.user.is_authenticated:

        requested_expert_ids = list(
            CoachingRequest.objects.filter(
                athlete=request.user,
                status__in=[
                    'pending',
                    'accepted'
                ]
            ).values_list(
                'expert_id',
                flat=True
            )
        )

    return render(
        request,
        'dashboard/experts_list.html',
        {
            'experts': experts,
            'requested_expert_ids':
                requested_expert_ids,
        }
    )

from django.utils import timezone
from django.contrib.auth.decorators import user_passes_test

@user_passes_test(
    is_staff_user,
    login_url='first:login'
)
def admin_dashboard_view(request):

    pending_verifications = (
        ExpertVerification.objects
        .filter(status='pending')
        .select_related(
            'expert',
            'expert__profile',
            'expert__expert_profile'
        )
        .order_by('-created_at')
    )

    recent_users = (
        User.objects
        .order_by('-date_joined')[:20]
    )

    context = {

        'total_users':
            User.objects.count(),

        'athlete_count':
            Profile.objects.filter(
                role='athlete'
            ).count(),

        'expert_count':
            Profile.objects.filter(
                role='expert'
            ).count(),

        'admin_count':
            User.objects.filter(
                is_staff=True
            ).count(),

        'active_programs_count':
            Program.objects.filter(
                is_active=True
            ).count(),

        'pending_requests_count':
            CoachingRequest.objects.filter(
                status='pending'
            ).count(),

        'total_requests_count':
            CoachingRequest.objects.count(),

        'pending_verifications':
            pending_verifications,

        'recent_users':
            recent_users,
    }

    return render(
        request,
        'dashboard/admin_dashboard.html',
        context
    )


@user_passes_test(is_staff_user, login_url='first:login')
def admin_experts_view(request):

    query = request.GET.get('q', '').strip()
    expert_type = request.GET.get('type', '').strip()
    status = request.GET.get('status', '').strip()
    featured = request.GET.get('featured', '').strip()

    experts = (
        ExpertProfile.objects
        .select_related('user', 'user__profile')
        .all()
        .order_by('-created_at')
    )

    # جستجو
    if query:
        experts = experts.filter(
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query) |
            Q(user__username__icontains=query) |
            Q(user__email__icontains=query) |
            Q(bio__icontains=query)
        )

    # نوع تخصص
    if expert_type:
        experts = experts.filter(
            expert_type=expert_type
        )

    # وضعیت احراز
    if status in ['pending', 'approved', 'rejected']:
        experts = experts.filter(
            user__expert_verification__status=status
        )

    elif status == 'none':
        experts = experts.filter(
            user__expert_verification__isnull=True
        )

    # ویژه
    if featured == '1':
        experts = experts.filter(is_featured=True)

    elif featured == '0':
        experts = experts.filter(is_featured=False)

    # آمار
    total_experts = ExpertProfile.objects.count()

    approved_experts = ExpertProfile.objects.filter(
        user__expert_verification__status='approved'
    ).count()

    pending_experts = ExpertProfile.objects.filter(
        user__expert_verification__status='pending'
    ).count()

    rejected_experts = ExpertProfile.objects.filter(
        user__expert_verification__status='rejected'
    ).count()

    featured_experts = ExpertProfile.objects.filter(
        is_featured=True
    ).count()

    context = {
        'experts': experts,

        'total_experts': total_experts,
        'approved_experts': approved_experts,
        'pending_experts': pending_experts,
        'rejected_experts': rejected_experts,
        'featured_experts': featured_experts,

        'expert_types': ExpertProfile.EXPERT_TYPES,

        'query': query,
        'active_type': expert_type,
        'active_status': status,
        'active_featured': featured,
    }

    return render(
        request,
        'dashboard/admin_experts.html',
        context
    )


@user_passes_test(is_staff_user, login_url='first:login')
def toggle_expert_featured_view(request, expert_id):

    if request.method != 'POST':
        return redirect('first:admin_experts')

    expert = get_object_or_404(
        ExpertProfile,
        id=expert_id
    )

    expert.is_featured = not expert.is_featured
    expert.save(update_fields=['is_featured'])

    if expert.is_featured:
        messages.success(
            request,
            'متخصص به لیست ویژه‌ها اضافه شد.'
        )
    else:
        messages.info(
            request,
            'متخصص از لیست ویژه‌ها خارج شد.'
        )

    return redirect('first:admin_experts')


@user_passes_test(is_staff_user, login_url='first:login')
@user_passes_test(can_review_expert_verification, login_url='first:login')
def admin_expert_verification_view(request, expert_id):

    expert = get_object_or_404(
        ExpertProfile.objects.select_related(
            'user',
            'user__profile',
            'user__expert_verification',
        ),
        id=expert_id
    )

    verification = getattr(
        expert.user,
        'expert_verification',
        None
    )

    return render(
        request,
        'dashboard/admin_expert_verification.html',
        {
            'expert': expert,
            'verification': verification,
        }
    )


@user_passes_test(can_review_expert_verification, login_url='first:login')
def admin_expert_document_view(request, verification_id, document_type):
    verification = get_object_or_404(ExpertVerification, pk=verification_id)
    allowed_fields = {
        'certificate': verification.certificate,
        'identity': verification.identity_document,
        'additional': verification.additional_document,
    }
    document = allowed_fields.get(document_type)
    if document is None or not document:
        raise Http404

    # Only senior admins and expert-review admins may access identity documents.
    profile = AdminProfile.objects.filter(user=request.user).first()
    if not request.user.is_superuser and (
        profile is None or profile.role not in ('senior', 'experts')
    ):
        raise Http404

    response = FileResponse(
        document.open('rb'),
        as_attachment=True,
        filename=document.name.rsplit('/', 1)[-1],
    )
    response['X-Content-Type-Options'] = 'nosniff'
    response['Cache-Control'] = 'private, no-store'
    return response


@user_passes_test(is_staff_user, login_url='first:login')
def admin_expert_verification_action_view(
    request,
    verification_id
):

    if request.method != 'POST':
        return redirect('first:admin_experts')

    verification = get_object_or_404(
        ExpertVerification,
        id=verification_id
    )

    action = request.POST.get('action')
    rejection_reason = request.POST.get(
        'rejection_reason',
        ''
    ).strip()

    if action == 'approve':

        verification.status = 'approved'
        verification.rejection_reason = ''
        verification.reviewed_by = request.user
        verification.reviewed_at = timezone.now()
        verification.save()

        messages.success(
            request,
            'مدارک متخصص با موفقیت تأیید شد.'
        )

    elif action == 'reject':

        if not rejection_reason:
            messages.error(
                request,
                'برای رد درخواست باید دلیل را وارد کنی.'
            )

            return redirect(
                'first:admin_expert_verification',
                verification.expert.expert_profile.id
            )

        verification.status = 'rejected'
        verification.rejection_reason = rejection_reason
        verification.reviewed_by = request.user
        verification.reviewed_at = timezone.now()
        verification.save()

        messages.info(
            request,
            'درخواست متخصص رد شد.'
        )

    return redirect(
        'first:admin_expert_verification',
        verification.expert.expert_profile.id
    )
# =========================================================
# ADMIN - PROGRAMS
# =========================================================

@user_passes_test(
    is_staff_user,
    login_url='first:login'
)
def admin_programs_view(request):

    query = request.GET.get('q', '').strip()
    program_type = request.GET.get('type', '')
    status = request.GET.get('status', '')

    programs = (
        Program.objects
        .select_related(
            'athlete',
            'expert'
        )
        .annotate(
            workout_day_count=Count(
                'workout_days',
                distinct=True
            )
        )
        .order_by('-created_at')
    )

    # -------------------------
    # SEARCH
    # -------------------------

    if query:

        programs = programs.filter(
            Q(title__icontains=query) |
            Q(
                athlete__first_name__icontains=query
            ) |
            Q(
                athlete__last_name__icontains=query
            ) |
            Q(
                athlete__username__icontains=query
            ) |
            Q(
                expert__first_name__icontains=query
            ) |
            Q(
                expert__last_name__icontains=query
            ) |
            Q(
                expert__username__icontains=query
            )
        )

    # -------------------------
    # PROGRAM TYPE
    # -------------------------

    if program_type in [
        'smart',
        'expert',
        'manual',
    ]:

        programs = programs.filter(
            program_type=program_type
        )

    # -------------------------
    # STATUS
    # -------------------------

    if status == 'active':

        programs = programs.filter(
            is_active=True
        )

    elif status == 'inactive':

        programs = programs.filter(
            is_active=False
        )

    all_programs_count = Program.objects.count()

    active_programs_count = Program.objects.filter(
        is_active=True
    ).count()

    inactive_programs_count = Program.objects.filter(
        is_active=False
    ).count()

    smart_programs_count = Program.objects.filter(
        program_type='smart'
    ).count()

    context = {

        'programs': programs,

        'query': query,

        'selected_type': program_type,

        'selected_status': status,

        'all_programs_count': all_programs_count,

        'active_programs_count': active_programs_count,

        'inactive_programs_count': inactive_programs_count,

        'smart_programs_count': smart_programs_count,

        'program_types': (
            Program.objects
            .model
            ._meta
            .get_field('program_type')
            .choices
        ),
    }

    return render(
        request,
        'dashboard/admin_programs.html',
        context
    )


# =========================================================
# ADMIN - TOGGLE PROGRAM
# =========================================================

@user_passes_test(
    is_staff_user,
    login_url='first:login'
)
def toggle_program_active_view(
    request,
    program_id
):

    if request.method != 'POST':

        return redirect(
            'first:admin_programs'
        )

    program = get_object_or_404(
        Program,
        id=program_id
    )

    program.is_active = not program.is_active

    program.save(
        update_fields=['is_active']
    )

    if program.is_active:

        messages.success(
            request,
            'برنامه فعال شد.'
        )

    else:

        messages.info(
            request,
            'برنامه غیرفعال شد.'
        )

    return redirect(
        'first:admin_programs'
    )

@user_passes_test(
    is_staff_user,
    login_url='first:login'
)
def admin_users_view(request):

    users = (
        User.objects
        .select_related('profile')
        .order_by('-date_joined')
    )

    return render(
        request,
        'dashboard/admin_users.html',
        {
            'users': users
        }
    )

@user_passes_test(
    is_staff_user,
    login_url='first:login'
)
def toggle_user_active_view(
    request,
    user_id
):

    if request.method != 'POST':
        return redirect(
            'first:admin_users'
        )

    target_user = get_object_or_404(
        User,
        id=user_id
    )

    # Staff users must not be able to disable superusers or other staff accounts.
    if target_user.is_superuser or (target_user.is_staff and not request.user.is_superuser):
        messages.error(
            request,
            'اجازه تغییر وضعیت این حساب را نداری.'
        )
        return redirect('first:admin_users')

    # ادمین نمی‌تواند خودش را غیرفعال کند
    if target_user == request.user:
        messages.error(
            request,
            'نمی‌توانی حساب خودت را غیرفعال کنی.'
        )
        return redirect('first:admin_users')

    target_user.is_active = (
        not target_user.is_active
    )

    target_user.save(
        update_fields=['is_active']
    )

    messages.success(
        request,
        'وضعیت کاربر تغییر کرد.'
    )

    return redirect(
        'first:admin_users'
    )

def is_superuser(user):

    return (
        user.is_authenticated
        and user.is_superuser
    )

@user_passes_test(
    is_superuser,
    login_url='first:login'
)
def admin_management_view(request):

    admins = User.objects.filter(
        is_staff=True
    ).order_by('-date_joined')

    return render(
        request,
        'dashboard/admin_management.html',
        {
            'admins': admins
        }
    )

@user_passes_test(
    is_superuser,
    login_url='first:login'
)
def toggle_admin_view(
    request,
    user_id
):

    if request.method != 'POST':
        return redirect(
            'first:admin_management'
        )

    target_user = get_object_or_404(
        User,
        id=user_id
    )

    if target_user == request.user:

        messages.error(
            request,
            'نمی‌توانی دسترسی ادمین خودت را تغییر بدهی.'
        )

        return redirect(
            'first:admin_management'
        )

    target_user.is_staff = (
        not target_user.is_staff
    )

    target_user.save(
        update_fields=['is_staff']
    )

    messages.success(
        request,
        'دسترسی ادمین تغییر کرد.'
    )

    return redirect(
        'first:admin_management'
    )

@user_passes_test(is_staff_user, login_url='first:login')
def customizer_view(request):
    """صفحه کاستومایزر زنده (ویژه ادمین‌ها)"""
    return render(request, 'dashboard/customizer.html')


CUSTOMIZER_DEFAULTS = {
    'enabled': False,
    'preset': 'custom',
    'primaryColor': '#7BAE3F',
    'headerBg': '#ffffff',
    'themeMode': 'light',
    'borderRadius': '12px',
    'fontFamily': '',
    'baseFontSize': 16,
    'pagePath': '/',
    'elements': [],
}


def _clean_customizer_color(value, fallback):
    value = str(value or '').strip()
    if re.fullmatch(r'#[0-9a-fA-F]{6}', value):
        return value.lower()
    return fallback


def _clean_customizer_number(value, fallback=0, minimum=-5000, maximum=5000):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return fallback
    return max(minimum, min(maximum, number))


def _clean_customizer_payload(payload):
    cleaned = dict(CUSTOMIZER_DEFAULTS)
    cleaned['enabled'] = True
    cleaned['preset'] = str(payload.get('preset', 'custom'))[:50]
    cleaned['primaryColor'] = _clean_customizer_color(
        payload.get('primaryColor'),
        CUSTOMIZER_DEFAULTS['primaryColor'],
    )
    cleaned['headerBg'] = _clean_customizer_color(
        payload.get('headerBg'),
        CUSTOMIZER_DEFAULTS['headerBg'],
    )
    cleaned['themeMode'] = (
        payload.get('themeMode')
        if payload.get('themeMode') in {'light', 'dark'}
        else CUSTOMIZER_DEFAULTS['themeMode']
    )
    cleaned['borderRadius'] = (
        payload.get('borderRadius')
        if payload.get('borderRadius') in {'0px', '4px', '6px', '8px', '10px', '12px', '30px'}
        else CUSTOMIZER_DEFAULTS['borderRadius']
    )
    cleaned['fontFamily'] = str(payload.get('fontFamily', ''))[:120]
    cleaned['baseFontSize'] = int(
        _clean_customizer_number(
            payload.get('baseFontSize'),
            CUSTOMIZER_DEFAULTS['baseFontSize'],
            12,
            22,
        )
    )
    cleaned['pagePath'] = str(payload.get('pagePath', '/'))[:200] or '/'

    elements = []
    for item in payload.get('elements', [])[:500]:
        if not isinstance(item, dict):
            continue

        selector = str(item.get('selector', '')).strip()[:500]
        if not selector:
            continue

        element = {
            'selector': selector,
            'x': _clean_customizer_number(item.get('x'), 0),
            'y': _clean_customizer_number(item.get('y'), 0),
        }

        if item.get('textChanged'):
            element['textChanged'] = True
            element['text'] = str(item.get('text', ''))[:5000]

        if item.get('textColor'):
            element['textColor'] = _clean_customizer_color(
                item.get('textColor'),
                '#000000',
            )

        if item.get('backgroundColor'):
            element['backgroundColor'] = _clean_customizer_color(
                item.get('backgroundColor'),
                '#ffffff',
            )

        elements.append(element)

    cleaned['elements'] = elements
    return cleaned


def customizer_settings_view(request):
    """Public read / staff-only write endpoint for visual customizer settings."""
    if request.method == 'GET':
        customization = SiteCustomization.objects.filter(pk='global').first()
        data = dict(CUSTOMIZER_DEFAULTS)
        if customization:
            data.update(customization.data or {})
        return JsonResponse(data)

    if request.method != 'POST':
        return JsonResponse({'detail': 'Method not allowed.'}, status=405)

    if not request.user.is_authenticated or not request.user.is_staff:
        return JsonResponse({'detail': 'Forbidden.'}, status=403)

    try:
        payload = json.loads(request.body or '{}')
    except json.JSONDecodeError:
        return JsonResponse({'detail': 'Invalid JSON.'}, status=400)

    if payload.get('reset') is True:
        SiteCustomization.objects.filter(pk='global').delete()
        return JsonResponse(dict(CUSTOMIZER_DEFAULTS))

    cleaned = _clean_customizer_payload(payload)
    SiteCustomization.objects.update_or_create(
        pk='global',
        defaults={'data': cleaned},
    )
    return JsonResponse(cleaned)

@user_passes_test(
    is_staff_user,
    login_url='first:login'
)
def admin_users_view(request):

    query = request.GET.get('q', '').strip()
    role = request.GET.get('role', '')
    status = request.GET.get('status', '')

    users = (
        User.objects
        .select_related('profile', 'expert_profile')
        .order_by('-date_joined')
    )

    if query:
        users = users.filter(
            Q(username__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(email__icontains=query)
        )

    if role in ['athlete', 'expert']:
        users = users.filter(
            profile__role=role
        )

    if status == 'active':
        users = users.filter(
            is_active=True
        )

    elif status == 'inactive':
        users = users.filter(
            is_active=False
        )

    context = {
        'users': users,
        'query': query,
        'selected_role': role,
        'selected_status': status,
        'total_users': User.objects.count(),
    }

    return render(
        request,
        'dashboard/admin_users.html',
        context
    )

@user_passes_test(
    is_superuser,
    login_url='first:login'
)
def admin_management_view(request):

    if request.method == 'POST':

        action = request.POST.get(
            'action'
        )

        # -------------------------
        # ADD ADMIN
        # -------------------------

        if action == 'add_admin':

            user_id = request.POST.get(
                'user_id'
            )

            admin_role = request.POST.get(
                'admin_role'
            )

            user = get_object_or_404(
                User,
                id=user_id
            )

            valid_roles = dict(
                AdminProfile.ROLE_CHOICES
            )

            if admin_role not in valid_roles:
                messages.error(
                    request,
                    'نقش مدیر معتبر نیست.'
                )
                return redirect(
                    'first:admin_management'
                )

            if user.is_superuser:
                messages.info(
                    request,
                    'این کاربر از قبل مدیر ارشد سیستم است.'
                )
                return redirect(
                    'first:admin_management'
                )

            user.is_staff = True
            user.save(
                update_fields=['is_staff']
            )

            AdminProfile.objects.update_or_create(
                user=user,
                defaults={
                    'role': admin_role
                }
            )

            messages.success(
                request,
                f'{user.get_full_name() or user.username} به عنوان مدیر اضافه شد.'
            )

            return redirect(
                'first:admin_management'
            )


        # -------------------------
        # CHANGE ROLE
        # -------------------------

        if action == 'change_role':

            user_id = request.POST.get(
                'user_id'
            )

            admin_role = request.POST.get(
                'admin_role'
            )

            user = get_object_or_404(
                User,
                id=user_id,
                is_staff=True
            )

            valid_roles = dict(
                AdminProfile.ROLE_CHOICES
            )

            if admin_role not in valid_roles:
                messages.error(
                    request,
                    'نقش مدیر معتبر نیست.'
                )
                return redirect(
                    'first:admin_management'
                )

            AdminProfile.objects.update_or_create(
                user=user,
                defaults={
                    'role': admin_role
                }
            )

            messages.success(
                request,
                'نقش مدیر با موفقیت تغییر کرد.'
            )

            return redirect(
                'first:admin_management'
            )


    admins = (
        User.objects
        .filter(is_staff=True)
        .select_related('admin_profile')
        .order_by(
            '-is_superuser',
            'first_name',
            'username'
        )
    )

    available_users = (
        User.objects
        .filter(
            is_active=True,
            is_staff=False,
            is_superuser=False
        )
        .order_by(
            'first_name',
            'username'
        )
    )

    context = {
        'admins': admins,
        'available_users': available_users,
        'admin_roles': AdminProfile.ROLE_CHOICES,
    }

    return render(
        request,
        'dashboard/admin_management.html',
        context
    )

@user_passes_test(
    is_superuser,
    login_url='first:login'
)
def toggle_admin_view(request, user_id):

    if request.method != 'POST':
        return redirect(
            'first:admin_management'
        )

    user = get_object_or_404(
        User,
        id=user_id,
        is_staff=True
    )

    if user.is_superuser:
        messages.error(
            request,
            'وضعیت مدیر ارشد اصلی قابل تغییر نیست.'
        )

        return redirect(
            'first:admin_management'
        )

    if user == request.user:
        messages.error(
            request,
            'نمی‌توانی دسترسی مدیریت خودت را حذف کنی.'
        )

        return redirect(
            'first:admin_management'
        )

    user.is_staff = False
    user.save(
        update_fields=['is_staff']
    )

    messages.info(
        request,
        'دسترسی مدیریتی کاربر حذف شد.'
    )

    return redirect(
        'first:admin_management'
    )

from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import render, redirect


def _login_attempt_cache_key(request):
    remote_ip = request.META.get('REMOTE_ADDR', 'unknown')
    username = (request.POST.get('username') or '').strip().lower()
    digest = hashlib.sha256(f'{remote_ip}:{username}'.encode()).hexdigest()
    return f'login-failures:{digest}'


def login_view(request):

    if request.user.is_authenticated:

        if request.user.is_staff:
            return redirect('first:admin_dashboard')

        if hasattr(request.user, 'profile'):

            if request.user.profile.role == 'athlete':
                return redirect('first:athlete_dashboard')

            if request.user.profile.role == 'expert':
                return redirect('first:expert_dashboard')

        return redirect('first:home')


    if request.method == 'POST':

        rate_key = _login_attempt_cache_key(request)
        if cache.get(rate_key, 0) >= 10:
            form = AuthenticationForm(request, data=request.POST)
            form.add_error(None, 'تعداد تلاش‌های ناموفق زیاد است. ۱۵ دقیقه دیگر دوباره امتحان کن.')
        else:
            form = AuthenticationForm(
                request,
                data=request.POST
            )

        if form.is_valid():

            cache.delete(rate_key)
            user = form.get_user()

            login(request, user)
        else:
            if cache.get(rate_key, 0) < 10:
                if not cache.add(rate_key, 1, timeout=900):
                    try:
                        cache.incr(rate_key)
                    except ValueError:
                        cache.set(rate_key, 1, timeout=900)

            # =========================
            # ADMIN
            # =========================

            if user.is_staff:
                return redirect('first:admin_dashboard')


            # =========================
            # ATHLETE / EXPERT
            # =========================

            if hasattr(user, 'profile'):

                if user.profile.role == 'athlete':
                    return redirect('first:athlete_dashboard')

                if user.profile.role == 'expert':
                    return redirect('first:expert_dashboard')


            return redirect('first:home')

    else:

        form = AuthenticationForm()


    return render(
        request,
        'accounts/login.html',
        {
            'form': form
        }
    )


from .models import WorkoutLog, WorkoutFeedback
from .forms import WorkoutFeedbackForm


@login_required
def workout_feedback_view(request, workout_log_id):
    workout_log = get_object_or_404(
        WorkoutLog,
        pk=workout_log_id,
        athlete=request.user,
    )

    feedback = WorkoutFeedback.objects.filter(
        workout_log=workout_log
    ).first()

    if request.method == "POST":
        form = WorkoutFeedbackForm(
            request.POST,
            instance=feedback,
        )

        if form.is_valid():
            saved_feedback = form.save(commit=False)
            saved_feedback.workout_log = workout_log
            saved_feedback.save()

            messages.success(request, "بازخورد تمرین با موفقیت ثبت شد.")
            return redirect("first:athlete_dashboard")
    else:
        form = WorkoutFeedbackForm(instance=feedback)

    return render(
        request,
        "dashboard/workout_feedback.html",
        {
            "form": form,
            "workout_log": workout_log,
        },
    )


@login_required
def start_workout_view(request):
    if request.method != "POST":
        return redirect("first:athlete_dashboard")

    user = request.user
    today_weekday = timezone.localtime().weekday()

    # اگر تمرینی شروع شده و هنوز تمام نشده، تمرین جدید نساز.
    unfinished = WorkoutLog.objects.filter(
        athlete=user,
        completed=False,
    ).first()

    if unfinished:
        messages.info(request, "یک تمرین ناتمام داری؛ ابتدا همان را تمام کن.")
        return redirect("first:athlete_dashboard")

    active_program = Program.objects.filter(
        athlete=user,
        is_active=True,
    ).first()

    if not active_program:
        messages.error(request, "برنامهٔ فعال برای شروع تمرین پیدا نشد.")
        return redirect("first:athlete_dashboard")

    today_workout = active_program.workout_days.filter(
        weekday=today_weekday
    ).first()

    if not today_workout:
        messages.error(request, "برای امروز تمرینی تعریف نشده است.")
        return redirect("first:athlete_dashboard")

    WorkoutLog.objects.create(
        athlete=user,
        workout_day=today_workout,
        completed=False,
        started_at=timezone.now(),
    )

    messages.success(request, "تمرین شروع شد! موفق باشی 💪")
    return redirect("first:athlete_dashboard")


@login_required
def finish_workout_view(request, workout_log_id):
    if request.method != "POST":
        return redirect("first:athlete_dashboard")

    workout_log = get_object_or_404(
        WorkoutLog,
        pk=workout_log_id,
        athlete=request.user,
        completed=False,
    )

    now = timezone.now()

    if workout_log.started_at:
        elapsed = (now - workout_log.started_at).total_seconds()
        workout_log.duration_minutes = max(0, int(elapsed // 60))

    workout_log.completed = True
    workout_log.save(update_fields=["completed", "duration_minutes"])

    messages.success(request, "تمرین ثبت شد! حالا می‌توانی بازخورد بدهی.")
    return redirect(
        "first:workout_feedback",
        workout_log_id=workout_log.pk,
    )
