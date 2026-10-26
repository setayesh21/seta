from django.contrib import admin

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import (
    User,
    Profile,
    AthleteProfile,
    ExpertProfile,
    Program,
    WorkoutDay,
    Exercise,
    WorkoutLog,
    ProgressEntry,
    PasswordResetCode,
)


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'is_staff']
    fieldsets = UserAdmin.fieldsets + (
        ('نقش', {'fields': ('role',)}),
    )


class ExerciseInline(admin.TabularInline):
    model = Exercise
    extra = 1


class WorkoutDayInline(admin.TabularInline):
    model = WorkoutDay
    extra = 1


@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ['title', 'athlete', 'expert', 'is_active', 'created_at']
    list_filter = ['is_active']
    inlines = [WorkoutDayInline]


@admin.register(WorkoutDay)
class WorkoutDayAdmin(admin.ModelAdmin):
    list_display = ['program', 'weekday', 'muscle_group']
    inlines = [ExerciseInline]


@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ['name', 'workout_day', 'sets', 'reps']


@admin.register(WorkoutLog)
class WorkoutLogAdmin(admin.ModelAdmin):
    list_display = ['athlete', 'workout_day', 'date']
    list_filter = ['date']


@admin.register(ProgressEntry)
class ProgressEntryAdmin(admin.ModelAdmin):
    list_display = ['athlete', 'weight', 'date']
    list_filter = ['date']


@admin.register(PasswordResetCode)
class PasswordResetCodeAdmin(admin.ModelAdmin):
    list_display = ['user', 'code', 'created_at', 'is_used']


admin.site.register(Profile)
admin.site.register(AthleteProfile)
admin.site.register(ExpertProfile)

from .models import CoachingRequest

admin.site.register(CoachingRequest)

from .models import Muscle, Equipment, MovementPattern, Restriction, ExerciseTemplate, Assessment, FitnessProfile, ProgramGeneration
from .models import WorkoutEngineSettings
from .local_forms import ExerciseTemplateForm, EngineSettingsForm


@admin.register(ExerciseTemplate)
class ExerciseTemplateAdmin(admin.ModelAdmin):
    form = ExerciseTemplateForm
    list_display = ['name', 'primary_muscle', 'difficulty', 'location', 'is_active']
    list_filter = ['difficulty', 'location', 'is_active']
    search_fields = ['name', 'slug']
    filter_horizontal = ['secondary_muscles', 'equipment', 'restrictions']


for model in [Muscle, Equipment, MovementPattern, Restriction, Assessment, FitnessProfile, ProgramGeneration]:
    admin.site.register(model)

@admin.register(WorkoutEngineSettings)
class WorkoutEngineSettingsAdmin(admin.ModelAdmin):
    form = EngineSettingsForm


from .models import PublicProgram, PublicWorkoutDay, PublicExercise


class PublicExerciseInline(admin.TabularInline):
    model = PublicExercise
    extra = 1


class PublicWorkoutDayInline(admin.StackedInline):
    model = PublicWorkoutDay
    extra = 1


@admin.register(PublicProgram)
class PublicProgramAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'goal',
        'level',
        'duration_weeks',
        'sessions_per_week',
        'is_active',
    )

    list_filter = (
        'goal',
        'level',
        'is_active',
    )

    search_fields = ('title', 'description')
    inlines = [PublicWorkoutDayInline]


@admin.register(PublicWorkoutDay)
class PublicWorkoutDayAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'program',
        'weekday',
        'order',
    )

    list_filter = ('weekday',)
    search_fields = ('title', 'program__title')
    inlines = [PublicExerciseInline]


@admin.register(PublicExercise)
class PublicExerciseAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'workout_day',
        'sets',
        'reps',
        'rest_seconds',
        'order',
    )

    search_fields = ('name', 'workout_day__title')
