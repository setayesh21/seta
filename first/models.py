#first/models.py

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

import secrets
from datetime import timedelta

from django.utils import timezone
from django.core.exceptions import ValidationError
from .private_storage import private_expert_document_storage
from urllib.parse import urlparse, parse_qs
import re
from .smart_engine.policy import default_policy


# =========================================================
# USER
# =========================================================

class User(AbstractUser):

    class Role(models.TextChoices):
        COACH = 'coach', 'مربی'
        ATHLETE = 'athlete', 'ورزشکار'

    role = models.CharField(
        max_length=10,
        choices=Role.choices
    )

    def __str__(self):
        return self.username


# =========================================================
# PROFILE
# =========================================================

class Profile(models.Model):

    ROLE_CHOICES = [
        ('athlete', 'ورزشکار'),
        ('expert', 'متخصص'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES
    )

    avatar = models.ImageField(
        upload_to='avatars/',
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"

# =========================================================
# ADMIN PROFILE
# =========================================================

class AdminProfile(models.Model):

    ROLE_CHOICES = [
        ('senior', 'مدیر ارشد'),
        ('users', 'مدیر کاربران'),
        ('experts', 'مدیر متخصصان'),
        ('programs', 'مدیر برنامه‌ها'),
        ('content', 'مدیر محتوا'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='admin_profile'
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='senior'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f'{self.user.username} - {self.get_role_display()}'
# =========================================================
# ATHLETE PROFILE
# =========================================================

class AthleteProfile(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='athlete_profile'
    )

    height = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text='قد به سانتی‌متر'
    )

    weight = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='وزن به کیلوگرم'
    )

    sport = models.CharField(
        max_length=100,
        blank=True
    )

    goal = models.CharField(
        max_length=200,
        blank=True
    )

    activity_level = models.CharField(
        max_length=50,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"ورزشکار: {self.user.username}"


# =========================================================
# EXPERT PROFILE
# =========================================================

# =========================================================
# EXPERT PROFILE
# =========================================================

class ExpertProfile(models.Model):

    EXPERT_TYPES = [
        ('bodybuilding', 'مربی بدنسازی'),
        ('fitness', 'مربی فیتنس'),
        ('nutrition', 'متخصص تغذیه'),
        ('yoga', 'مربی یوگا'),
        ('other', 'سایر'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='expert_profile'
    )

    expert_type = models.CharField(
        max_length=30,
        choices=EXPERT_TYPES
    )

    bio = models.TextField(
        blank=True
    )

    experience_years = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    rating = models.DecimalField(
        max_digits=2,
        decimal_places=1,
        default=0
    )

    review_count = models.PositiveIntegerField(
        default=0
    )

    client_count = models.PositiveIntegerField(
        default=0
    )

    is_featured = models.BooleanField(
        default=False
    )

    profile_image = models.ImageField(
        upload_to='experts/',
        null=True,
        blank=True
    )

    introduction_video = models.FileField(
        upload_to='expert_videos/',
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"متخصص: {self.user.username}"


# =========================================================
# EXPERT VERIFICATION
# =========================================================

class ExpertVerification(models.Model):

    STATUS_CHOICES = [
        ('pending', 'در انتظار بررسی'),
        ('approved', 'تأیید شده'),
        ('rejected', 'رد شده'),
    ]

    expert = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='expert_verification'
    )

    national_id = models.CharField(
        max_length=20,
        blank=True
    )

    certificate = models.FileField(
        upload_to='certificates/',
        storage=private_expert_document_storage,
        null=True,
        blank=True
    )

    identity_document = models.FileField(
        upload_to='identity/',
        storage=private_expert_document_storage,
        null=True,
        blank=True
    )

    additional_document = models.FileField(
        upload_to='additional/',
        storage=private_expert_document_storage,
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    rejection_reason = models.TextField(
        blank=True
    )

    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='expert_verifications_reviewed'
    )

    reviewed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f'{self.expert.username} - {self.get_status_display()}'
# =========================================================
# PASSWORD RESET
# =========================================================

class PasswordResetCode(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    code = models.CharField(
        max_length=128
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    is_used = models.BooleanField(
        default=False
    )

    def is_expired(self):
        return timezone.now() > (
            self.created_at + timedelta(minutes=10)
        )

    @staticmethod
    def generate_code():
        return str(secrets.randbelow(900000) + 100000)


# =========================================================
# SMART ENGINE
# MUSCLES
# =========================================================

class Muscle(models.Model):

    name = models.CharField(
        max_length=100,
        unique=True
    )

    slug = models.SlugField(
        max_length=120,
        unique=True
    )

    description = models.TextField(
        blank=True
    )

    def __str__(self):
        return self.name


# =========================================================
# SMART ENGINE
# EQUIPMENT
# =========================================================

class Equipment(models.Model):

    name = models.CharField(
        max_length=100,
        unique=True
    )

    slug = models.SlugField(
        max_length=120,
        unique=True
    )

    def __str__(self):
        return self.name


# =========================================================
# SMART ENGINE
# MOVEMENT PATTERN
# =========================================================

class MovementPattern(models.Model):

    name = models.CharField(
        max_length=100,
        unique=True
    )

    slug = models.SlugField(
        max_length=120,
        unique=True
    )

    def __str__(self):
        return self.name


# =========================================================
# SMART ENGINE
# RESTRICTION
# =========================================================

class Restriction(models.Model):

    name = models.CharField(
        max_length=150,
        unique=True
    )

    description = models.TextField(
        blank=True
    )

    slug = models.SlugField(
    max_length=100,
    unique=True,
    null=True,
    blank=True
    )

    def __str__(self):
        return self.name


# =========================================================
# PROGRAM
# =========================================================

class Program(models.Model):

    athlete = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='programs',
        null=True,
        blank=True,
    )

    expert = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_programs'
    )

    title = models.CharField(
        max_length=150
    )

    source_public_program = models.ForeignKey(
        'PublicProgram', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='athlete_copies',
        help_text='Source of this saved public training plan',
    )

    # اطلاعات مربوط به Smart Engine
    program_type = models.CharField(
        max_length=20,
        choices=[
            ('standard', 'برنامه استاندارد MyFit'),
            ('smart', 'برنامه هوشمند'),
            ('expert', 'برنامه متخصص'),
            ('manual', 'برنامه دستی'),
        ],
        default='smart', db_index=True
    )

    split_type = models.CharField(
        max_length=40,
        default='full_body'
    )

    description = models.TextField(blank=True)
    goal = models.CharField(blank=True, db_index=True, max_length=50)
    level = models.CharField(blank=True, db_index=True, max_length=30)
    location = models.CharField(max_length=20, choices=[('gym', 'باشگاه'), ('home', 'خانه'), ('both', 'خانه و باشگاه')], default='gym')
    requirements = models.JSONField(blank=True, default=list, help_text='تجهیزات یا نیازمندی‌های برنامه')
    session_duration = models.PositiveIntegerField(blank=True, null=True, help_text='مدت تقریبی هر جلسه به دقیقه')

    duration_weeks = models.PositiveIntegerField(
        default=4
    )

    sessions_per_week = models.PositiveIntegerField(
        default=3
    )

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['athlete', 'source_public_program'],
                                    name='one_public_program_per_athlete'),
        ]

    def __str__(self):
        return f"{self.title} - {self.athlete.username if self.athlete else 'عمومی'}"


# =========================================================
# WORKOUT DAY
# =========================================================

WEEKDAY_CHOICES = [
    (0, 'دوشنبه'),
    (1, 'سه‌شنبه'),
    (2, 'چهارشنبه'),
    (3, 'پنج‌شنبه'),
    (4, 'جمعه'),
    (5, 'شنبه'),
    (6, 'یکشنبه'),
]


class WorkoutDay(models.Model):

    program = models.ForeignKey(
        Program,
        on_delete=models.CASCADE,
        related_name='workout_days'
    )

    weekday = models.IntegerField(
        choices=WEEKDAY_CHOICES
    )

    muscle_group = models.CharField(
        max_length=100
    )

    # امکانات جدید Engine
    title = models.CharField(
        max_length=150,
        blank=True
    )

    focus = models.CharField(
        max_length=100,
        blank=True
    )

    estimated_minutes = models.PositiveIntegerField(
        default=45
    )

    order = models.PositiveIntegerField(
        default=1
    )

    def __str__(self):
        return f"{self.get_weekday_display()} - {self.muscle_group}"


# =========================================================
# EXERCISE
# =========================================================
# این مدل عمداً ساختار قبلی را حفظ می‌کند
# تا Viewهای فعلی پروژه خراب نشوند.

class Exercise(models.Model):

    workout_day = models.ForeignKey(
        WorkoutDay,
        on_delete=models.CASCADE,
        related_name='exercises'
    )

    name = models.CharField(
        max_length=150
    )

    sets = models.PositiveIntegerField()

    reps = models.PositiveIntegerField()

    hold_seconds = models.PositiveIntegerField(null=True, blank=True)

    # اطلاعات اضافی Smart Engine
    order = models.PositiveIntegerField(
        default=1
    )

    rest_seconds = models.PositiveIntegerField(
        default=90
    )

    target_rir = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    tempo = models.CharField(
        max_length=30,
        blank=True
    )

    notes = models.TextField(
        blank=True
    )

    # تمرین مادر از دیتابیس حرکات
    template = models.ForeignKey(
        'ExerciseTemplate',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='workout_assignments'

    )

    def __str__(self):
        return f"{self.name} ({self.sets}x{self.reps})"


# =========================================================
# EXERCISE TEMPLATE
# بانک اصلی حرکات برای Smart Engine
# =========================================================

class ExerciseTemplate(models.Model):

    LEVEL_CHOICES = [
        ('beginner', 'مبتدی'),
        ('intermediate', 'متوسط'),
        ('advanced', 'پیشرفته'),
    ]

    LOCATION_CHOICES = [
        ('gym', 'باشگاه'),
        ('home', 'خانه'),
        ('both', 'هر دو'),
    ]

    name = models.CharField(
        max_length=150
    )

    slug = models.SlugField(
        max_length=180,
        unique=True
    )

    description = models.TextField(
        blank=True
    )

    instructions = models.TextField(
        blank=True
    )

    tips = models.TextField(
        blank=True
    )

    # عضله اصلی
    primary_muscle = models.ForeignKey(
        Muscle,
        on_delete=models.PROTECT,
        related_name='primary_exercise_templates'
    )

    # عضلات فرعی
    secondary_muscles = models.ManyToManyField(
        Muscle,
        blank=True,
        related_name='secondary_exercise_templates'
    )

    # تجهیزات
    equipment = models.ManyToManyField(
        Equipment,
        blank=True,
        related_name='exercise_templates'
    )

    # الگوی حرکت
    movement_pattern = models.ForeignKey(
        MovementPattern,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='exercise_templates'
    )

    # محدودیت‌ها
    restrictions = models.ManyToManyField(
        Restriction,
        blank=True,
        related_name='exercise_templates'
    )

    difficulty = models.CharField(
        max_length=20,
        choices=LEVEL_CHOICES,
        default='beginner'
    )

    location = models.CharField(
        max_length=20,
        choices=LOCATION_CHOICES,
        default='gym'
    )

    # مثال:
    # ["muscle_gain", "bulk", "strength"]
    goals = models.JSONField(
        default=list,
        blank=True
    )

    is_compound = models.BooleanField(
        default=False
    )

    is_unilateral = models.BooleanField(
        default=False
    )

    estimated_minutes = models.PositiveIntegerField(
        default=5
    )

    image = models.ImageField(
        upload_to='exercises/',
        null=True,
        blank=True
    )

    video = models.FileField(
        upload_to='exercise_videos/',
        null=True,
        blank=True
    )

    demo_gif = models.ImageField(upload_to='exercise_gifs/', blank=True, verbose_name='گیف آموزشی')
    video_url = models.URLField(blank=True, max_length=500, verbose_name='لینک ویدیو آموزشی')
    media_attribution = models.TextField(blank=True, verbose_name='منبع و مجوز رسانه')
    video_kind = models.CharField(max_length=10, default='demo', choices=[('demo', 'ویدیو اجرای حرکت'), ('guide', 'راهنمای تصویری مرحله‌به‌مرحله')])
    prescription_type = models.CharField(max_length=10, default='reps', choices=[('reps', 'تکرار'), ('time', 'زمان نگه‌داشتن')])

    @property
    def video_embed_url(self):
        parsed = urlparse(self.video_url)
        host = (parsed.hostname or '').lower()
        video_id = ''
        if host in ('youtube.com', 'www.youtube.com', 'www.youtube-nocookie.com'):
            video_id = parse_qs(parsed.query).get('v', [''])[0] if parsed.path == '/watch' else parsed.path.rsplit('/', 1)[-1]
        elif host == 'youtu.be':
            video_id = parsed.path.strip('/')
        if re.fullmatch(r'[A-Za-z0-9_-]{11}', video_id):
            return f'https://www.youtube-nocookie.com/embed/{video_id}'
        if host in ('vimeo.com', 'player.vimeo.com') and parsed.path.rsplit('/', 1)[-1].isdigit():
            return 'https://player.vimeo.com/video/' + parsed.path.rsplit('/', 1)[-1]
        return ''

    @property
    def has_instructional_media(self):
        return bool(self.image and (self.demo_gif or self.video))

    def clean(self):
        super().clean()
        if self.video_url and not self.video_embed_url:
            raise ValidationError({'video_url': 'لینک معتبر ویدیو از YouTube یا Vimeo وارد کنید؛ برای فایل مستقل از آپلود ویدیو استفاده کنید.'})
        if self.is_active and not self.has_instructional_media:
            raise ValidationError('حرکت فعال باید عکس و گیف آموزشی یا ویدیوی محلی داشته باشد. برای تکمیل بعدی، آن را غیرفعال ذخیره کنید.')

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    compound = models.BooleanField(default=False)

    unilateral = models.BooleanField(default=False)

    def __str__(self):
        return self.name


# =========================================================
# EXERCISE ALTERNATIVE
# =========================================================

class WorkoutEngineSettings(models.Model):
    model_enabled = models.BooleanField(default=True, verbose_name='مدل فعال باشد')
    ranking_enabled = models.BooleanField(default=True, verbose_name='انتخاب حرکت با مدل')
    dose_enabled = models.BooleanField(default=True, verbose_name='ست، تکرار و استراحت با مدل')
    policy = models.JSONField(default=default_policy)
    updated_at = models.DateTimeField(auto_now=True)

    @classmethod
    def current(cls):
        return cls.objects.filter(pk=1).first() or cls(pk=1)


class ExerciseAlternative(models.Model):

    exercise = models.ForeignKey(
        ExerciseTemplate,
        on_delete=models.CASCADE,
        related_name='alternatives'
    )

    alternative = models.ForeignKey(
        ExerciseTemplate,
        on_delete=models.CASCADE,
        related_name='alternative_for'
    )

    reason = models.CharField(
        max_length=200,
        blank=True
    )

    priority = models.PositiveIntegerField(
        default=1
    )

    class Meta:
        unique_together = (
            'exercise',
            'alternative'
        )

    def __str__(self):
        return f"{self.exercise.name} → {self.alternative.name}"


# =========================================================
# ASSESSMENT
# =========================================================

class Assessment(models.Model):

    GOAL_CHOICES = [
        ('muscle', 'عضله‌سازی'),
        ('fat_loss', 'چربی‌سوزی'),
        ('strength', 'افزایش قدرت'),
        ('mass', 'افزایش حجم'),
        ('endurance', 'افزایش استقامت'),
        ('beginner', 'شروع از صفر'),
    ]

    LEVEL_CHOICES = [
        ('beginner', 'مبتدی'),
        ('intermediate', 'متوسط'),
        ('advanced', 'پیشرفته'),
    ]

    LOCATION_CHOICES = [
        ('gym', 'باشگاه'),
        ('home', 'خانه'),
        ('mixed', 'هر دو'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='assessment'
    )

    # -------------------------
    # اطلاعات پایه
    # -------------------------

    age = models.PositiveIntegerField()

    gender = models.CharField(
        max_length=20
    )

    height = models.PositiveIntegerField(
        help_text='قد به سانتی‌متر'
    )

    weight = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        help_text='وزن به کیلوگرم'
    )

    # -------------------------
    # هدف
    # -------------------------

    goal = models.CharField(
        max_length=30,
        choices=GOAL_CHOICES
    )

    level = models.CharField(
        max_length=30,
        choices=LEVEL_CHOICES
    )

    experience_months = models.PositiveIntegerField(
        default=0
    )

    # -------------------------
    # برنامه تمرین
    # -------------------------

    sessions_per_week = models.PositiveIntegerField(
        default=0
    )

    training_split = models.CharField(max_length=30, default='auto', choices=[
        ('auto', 'پیشنهاد خودکار بر اساس شرایط من'),
        ('full_body', 'تمام بدن با جلسات متفاوت'),
        ('upper_lower', 'بالاتنه / پایین‌تنه'),
        ('push_pull_legs', 'سینه و سرشانه / پشت و جلو بازو / پا'),
    ])

    training_location = models.CharField(
        max_length=20,
        choices=LOCATION_CHOICES
    )

    available_equipment = models.TextField(
        blank=True
    )

    equipment = models.ManyToManyField(Equipment, blank=True, related_name='assessments')
    restrictions = models.ManyToManyField(Restriction, blank=True, related_name='assessments')

    session_minutes = models.PositiveIntegerField(
        default=45
    )

    # -------------------------
    # آسیب
    # -------------------------

    has_injury = models.BooleanField(
        default=False
    )

    injury_description = models.TextField(
        blank=True
    )

    focus_area = models.CharField(
        max_length=100,
        blank=True
    )

    # -------------------------
    # سبک زندگی
    # -------------------------

    daily_activity = models.CharField(
        max_length=50,
        blank=True
    )

    sleep_hours = models.DecimalField(
        max_digits=3,
        decimal_places=1,
        default=7
    )

    job_mobility = models.CharField(
        max_length=100,
        blank=True
    )

    stress_level = models.CharField(
        max_length=50,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"ارزیابی {self.user.username}"


# =========================================================
# FITNESS PROFILE
# نتیجه تحلیل Assessment
# =========================================================

class FitnessProfile(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='fitness_profile'
    )

    assessment = models.OneToOneField(
        Assessment,
        on_delete=models.CASCADE,
        related_name='fitness_profile'
    )

    bmi = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True
    )

    bmi_category = models.CharField(
        max_length=50,
        blank=True
    )

    recovery_score = models.PositiveIntegerField(
        default=0
    )

    recovery_level = models.CharField(
        max_length=30,
        blank=True
    )

    training_capacity = models.CharField(
        max_length=30,
        blank=True
    )

    recommended_split = models.CharField(
        max_length=50,
        blank=True
    )

    volume_multiplier = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=1.00
    )

    intensity_multiplier = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=1.00
    )

    recommended_volume = models.CharField(
        max_length=30,
        blank=True
    )

    recommended_intensity = models.CharField(
        max_length=30,
        blank=True
    )

    summary = models.TextField(
        blank=True
    )

    analysis_data = models.JSONField(
        default=dict,
        blank=True
    )

    engine_version = models.CharField(
        max_length=30,
        default='1.0'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"Fitness Profile - {self.user.username}"


# =========================================================
# PROGRAM GENERATION
# ثبت هر بار اجرای Smart Engine
# =========================================================

class ProgramGeneration(models.Model):

    STATUS_CHOICES = [
        ('processing', 'در حال پردازش'),
        ('completed', 'تکمیل شده'),
        ('failed', 'ناموفق'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='program_generations'
    )

    assessment = models.ForeignKey(
        Assessment,
        on_delete=models.CASCADE,
        related_name='program_generations'
    )

    program = models.OneToOneField(
        Program,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='generation'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='processing'
    )

    engine_version = models.CharField(
        max_length=30,
        default='1.0'
    )

    result_data = models.JSONField(
        default=dict,
        blank=True
    )

    error_message = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    def __str__(self):
        return (
            f"Generation - "
            f"{self.user.username} - "
            f"{self.status}"
        )


# =========================================================
# WORKOUT LOG
# =========================================================

class WorkoutLog(models.Model):

    athlete = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='workout_logs'
    )

    workout_day = models.ForeignKey(
        WorkoutDay,
        on_delete=models.CASCADE
    )

    date = models.DateField(
        auto_now_add=True
    )

    duration_minutes = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    completed = models.BooleanField(
        default=True
    )

    notes = models.TextField(
        blank=True
    )

    started_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.athlete.username} - {self.date}"


class WorkoutSetEffort(models.Model):
    """Per-set perceived exertion recorded only during an authenticated workout."""
    workout_log = models.ForeignKey('WorkoutLog', on_delete=models.CASCADE, related_name='set_efforts')
    exercise = models.ForeignKey('Exercise', on_delete=models.CASCADE, related_name='set_efforts')
    set_number = models.PositiveSmallIntegerField()
    difficulty = models.PositiveSmallIntegerField(help_text='RPE from 1 to 10')
    elapsed_seconds = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['workout_log', 'exercise', 'set_number'],
                                    name='unique_effort_per_workout_set'),
            models.CheckConstraint(condition=models.Q(difficulty__gte=1, difficulty__lte=10),
                                   name='valid_workout_set_rpe'),
        ]
        ordering = ['exercise__order', 'set_number']

    def __str__(self):
        return f'{self.workout_log_id}/{self.exercise_id} #{self.set_number}: {self.difficulty}'


class WorkoutFeedback(models.Model):
    DIFFICULTY_CHOICES = [
        (1, 'خیلی آسان'),
        (2, 'آسان'),
        (3, 'متوسط'),
        (4, 'سخت'),
        (5, 'خیلی سخت'),
    ]

    SATISFACTION_CHOICES = [
        (1, 'خیلی ناراضی'),
        (2, 'ناراضی'),
        (3, 'معمولی'),
        (4, 'راضی'),
        (5, 'خیلی راضی'),
    ]

    workout_log = models.OneToOneField(
        'WorkoutLog',
        on_delete=models.CASCADE,
        related_name='feedback',
    )

    difficulty = models.PositiveSmallIntegerField(
        choices=DIFFICULTY_CHOICES,
    )

    satisfaction = models.PositiveSmallIntegerField(
        choices=SATISFACTION_CHOICES,
    )

    completed_as_planned = models.BooleanField(
        default=True,
    )

    comment = models.CharField(
        max_length=500,
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return (
            f'Feedback for workout log '
            f'{self.workout_log_id}'
        )

# =========================================================
# PROGRESS ENTRY
# =========================================================

class ProgressEntry(models.Model):

    athlete = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='progress_entries'
    )

    weight = models.DecimalField(
        max_digits=5,
        decimal_places=2
    )

    date = models.DateField(
        auto_now_add=True
    )

    body_fat = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True
    )

    notes = models.TextField(
        blank=True
    )

    def __str__(self):
        return (
            f"{self.athlete.username} - "
            f"{self.weight}kg - "
            f"{self.date}"
        )


# =========================================================
# COACHING REQUEST
# =========================================================

class CoachingRequest(models.Model):

    STATUS_CHOICES = [
        ('pending', 'در انتظار'),
        ('accepted', 'پذیرفته‌شده'),
        ('rejected', 'ردشده'),
    ]

    athlete = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_requests'
    )

    expert = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='received_requests'
    )

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='pending'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return (
            f"{self.athlete.username} -> "
            f"{self.expert.username} "
            f"({self.status})"
        )


class Article(models.Model):

    CATEGORY_CHOICES = [
        ('training', 'تمرین و بدنسازی'),
        ('nutrition', 'تغذیه'),
        ('recovery', 'ریکاوری'),
        ('lifestyle', 'سبک زندگی'),
        ('beginner', 'شروع از صفر'),
    ]

    title = models.CharField(
        max_length=250
    )

    slug = models.SlugField(
        max_length=250,
        unique=True
    )

    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES
    )

    excerpt = models.TextField()

    content = models.TextField()

    image_day = models.ImageField(
        upload_to='articles/articles/',
        blank=True,
        null=True
    )

    image_night = models.ImageField(
        upload_to='articles/articles/',
        blank=True,
        null=True
    )

    reading_time = models.PositiveIntegerField(
        default=5
    )

    is_featured = models.BooleanField(
        default=False
    )

    is_published = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    title = models.CharField(max_length=200)

    excerpt = models.CharField(max_length=300, blank=True)

    content = models.TextField(
        help_text='می‌تونه شامل تگ HTML مثل <h2>, <ul>, <li> باشه.'
    )

    category = models.CharField(max_length=100, blank=True)

    read_time = models.CharField(max_length=50, blank=True)

    # مسیر نسبی داخل static/، مثلاً: images/articles/article-00-day.webp
    hero_image_day = models.CharField(max_length=255, blank=True)
    hero_image_night = models.CharField(max_length=255, blank=True)

    published_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title    

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title



# =========================================================
# SITE CUSTOMIZATION
# =========================================================

class SiteCustomization(models.Model):
    """Singleton JSON-backed configuration for the visual site customizer."""

    key = models.CharField(
        max_length=32,
        primary_key=True,
        default='global',
        editable=False,
    )
    data = models.JSONField(
        default=dict,
        blank=True,
    )
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return 'Site customization'

# =========================================================
# PUBLIC PROGRAMS
# برنامه‌های عمومی و آماده سایت
# =========================================================

class PublicProgram(models.Model):

    GOAL_CHOICES = [
        ('mass', 'افزایش حجم'),
        ('fat_loss', 'چربی‌سوزی'),
        ('strength', 'افزایش قدرت'),
        ('fitness', 'تناسب اندام'),
    ]

    LEVEL_CHOICES = [
        ('beginner', 'مبتدی'),
        ('intermediate', 'متوسط'),
        ('advanced', 'پیشرفته'),
    ]

    title = models.CharField(
        max_length=150,
        verbose_name='عنوان برنامه'
    )

    description = models.TextField(
        blank=True,
        verbose_name='توضیحات'
    )

    goal = models.CharField(
        max_length=30,
        choices=GOAL_CHOICES,
        verbose_name='هدف'
    )

    level = models.CharField(
        max_length=20,
        choices=LEVEL_CHOICES,
        default='beginner',
        verbose_name='سطح'
    )

    duration_weeks = models.PositiveIntegerField(
        default=6,
        verbose_name='مدت برنامه به هفته'
    )

    sessions_per_week = models.PositiveIntegerField(
        default=3,
        verbose_name='جلسه در هفته'
    )

    # مسیر تصویر نسبت به پوشه static
    image = models.CharField(
        max_length=255,
        blank=True,
        default='images/program-default.webp',
        verbose_name='تصویر'
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name='فعال'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'برنامه عمومی'
        verbose_name_plural = 'برنامه‌های عمومی'

    def __str__(self):
        return self.title


class PublicWorkoutDay(models.Model):
    WEEKDAY_CHOICES = [
        (0, 'دوشنبه'),
        (1, 'سه‌شنبه'),
        (2, 'چهارشنبه'),
        (3, 'پنج‌شنبه'),
        (4, 'جمعه'),
        (5, 'شنبه'),
        (6, 'یکشنبه'),
    ]

    program = models.ForeignKey(
        PublicProgram,
        on_delete=models.CASCADE,
        related_name='workout_days',
        verbose_name='برنامه'
    )

    weekday = models.PositiveSmallIntegerField(
        choices=WEEKDAY_CHOICES,
        verbose_name='روز هفته'
    )

    title = models.CharField(
        max_length=150,
        verbose_name='عنوان جلسه'
    )

    focus = models.CharField(
        max_length=150,
        blank=True,
        verbose_name='تمرکز تمرین'
    )

    estimated_minutes = models.PositiveIntegerField(
        default=45,
        verbose_name='مدت جلسه به دقیقه'
    )

    order = models.PositiveIntegerField(
        default=1,
        verbose_name='ترتیب نمایش'
    )

    class Meta:
        ordering = ['order', 'weekday']
        verbose_name = 'روز برنامه عمومی'
        verbose_name_plural = 'روزهای برنامه عمومی'

    def __str__(self):
        return f'{self.program.title} - {self.title}'


class PublicExercise(models.Model):
    workout_day = models.ForeignKey(
        PublicWorkoutDay,
        on_delete=models.CASCADE,
        related_name='exercises',
        verbose_name='جلسه تمرینی'
    )

    name = models.CharField(
        max_length=150,
        verbose_name='نام حرکت'
    )

    sets = models.PositiveIntegerField(
        default=3,
        verbose_name='تعداد ست'
    )

    reps = models.PositiveIntegerField(
        default=12,
        verbose_name='تعداد تکرار'
    )

    rest_seconds = models.PositiveIntegerField(
        default=90,
        verbose_name='استراحت بین ست‌ها (ثانیه)'
    )

    notes = models.TextField(
        blank=True,
        verbose_name='نکات اجرای حرکت'
    )

    order = models.PositiveIntegerField(
        default=1,
        verbose_name='ترتیب نمایش'
    )

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'حرکت برنامه عمومی'
        verbose_name_plural = 'حرکات برنامه عمومی'

    def __str__(self):
        return self.name
