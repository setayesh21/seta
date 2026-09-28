from ..models import ExerciseTemplate

from .safety import SafetyEngine
from .rules import FOCUS_MUSCLES


class ExerciseSelector:

    def __init__(self, assessment, profile_data):
        self.assessment = assessment
        self.profile_data = profile_data
        self.safety = SafetyEngine(assessment)

    def normalize_text(self, text):
        if not text:
            return ''

        return (
            text.lower()
            .replace('ي', 'ی')
            .replace('ك', 'ک')
            .strip()
        )

    def equipment_matches(self, exercise):
        user_equipment = self.normalize_text(
            self.assessment.available_equipment
        )

        required = list(exercise.equipment.all())

        if not required:
            return True

        if not user_equipment:
            return False

        for equipment in required:
            name = self.normalize_text(equipment.name)
            slug = self.normalize_text(equipment.slug)

            if name in user_equipment or slug in user_equipment:
                return True

        return False

    def location_matches(self, exercise):
        location = self.assessment.training_location

        if location == 'mixed':
            return True

        exercise_location = exercise.location

        if not exercise_location:
            return True

        if exercise_location == 'both':
            return True

        return exercise_location == location

    def focus_matches(self, exercise, focus):
        focus = focus.lower()

        muscles = FOCUS_MUSCLES.get(focus, [])

        primary = exercise.primary_muscle.slug

        secondary = [
            muscle.slug
            for muscle in exercise.secondary_muscles.all()
        ]

        return (
            primary in muscles
            or any(muscle in muscles for muscle in secondary)
        )

    def score_exercise(self, exercise, focus='full_body'):
        score = 0

        goal = self.assessment.goal
        level = self.assessment.level

        goals = exercise.goals or []

        # هدف +30
        if goal in goals:
            score += 30

        # سطح +20
        if exercise.difficulty == level:
            score += 20

        # تجهیزات +20
        if not exercise.equipment.exists():
            score += 20
        elif self.equipment_matches(exercise):
            score += 20

        # الگوی حرکتی +10
        preferred_patterns = self.profile_data.get(
            'preferred_patterns',
            []
        )

        movement_pattern = exercise.movement_pattern

        if movement_pattern:
            pattern = movement_pattern.slug

            if pattern in preferred_patterns:
                score += 10

        # زمان +10
        session_minutes = int(
            self.assessment.session_minutes or 45
        )

        if exercise.estimated_minutes <= session_minutes:
            score += 10

        # ایمنی +10
        if self.safety.exercise_is_safe(exercise):
            score += 10

        # فوکوس عضلانی
        if self.focus_matches(exercise, focus):
            score += 15

        # محل تمرین
        if self.location_matches(exercise):
            score += 5

        return score

    def get_candidates(self, focus='full_body'):
        exercises = ExerciseTemplate.objects.filter(
            is_active=True
        ).prefetch_related(
            'equipment',
            'secondary_muscles',
            'restrictions',
        ).select_related(
            'primary_muscle',
            'movement_pattern',
        )

        candidates = []

        for exercise in exercises:

            if not self.location_matches(exercise):
                continue

            if not self.safety.exercise_is_safe(exercise):
                continue

            score = self.score_exercise(
                exercise,
                focus=focus
            )

            candidates.append(
                (score, exercise)
            )

        candidates.sort(
            key=lambda item: item[0],
            reverse=True
        )

        return candidates

    def select(self, count=5, focus='full_body'):
        candidates = self.get_candidates(focus)

        selected = []
        used_patterns = set()
        used_muscles = set()

        # اولویت با تنوع حرکات
        for score, exercise in candidates:

            pattern = (
                exercise.movement_pattern.slug
                if exercise.movement_pattern
                else None
            )

            muscle = exercise.primary_muscle.slug

            if (
                pattern in used_patterns
                and muscle in used_muscles
            ):
                continue

            selected.append(exercise)

            if pattern:
                used_patterns.add(pattern)

            used_muscles.add(muscle)

            if len(selected) >= count:
                break

        # اگر تنوع کافی نبود
        if len(selected) < count:
            for score, exercise in candidates:

                if exercise in selected:
                    continue

                selected.append(exercise)

                if len(selected) >= count:
                    break

        return selected