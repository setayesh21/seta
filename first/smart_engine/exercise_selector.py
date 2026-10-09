import re

from ..models import ExerciseTemplate
from .ml_model import LEVELS, LocalWorkoutModel
from .rules import FOCUS_MUSCLES
from .safety import SafetyEngine
from .training import policy_labels


class ExerciseSelector:
    def __init__(self, assessment, profile_data, model=None):
        self.assessment = assessment
        self.profile_data = profile_data
        self.safety = SafetyEngine(assessment)
        self.model = model or LocalWorkoutModel()
        self.equipment_ids = set(assessment.equipment.values_list('id', flat=True))

    @staticmethod
    def normalize_text(text):
        return (text or '').lower().replace('ي', 'ی').replace('ك', 'ک').strip()

    def equipment_matches(self, exercise):
        required = [item for item in exercise.equipment.all() if item.slug not in ('bodyweight', 'body_only')]
        if not required:
            return True
        text = self.normalize_text(self.assessment.available_equipment)
        if self.equipment_ids:
            return all(item.id in self.equipment_ids for item in required)
        if text == 'full_gym':
            return self.assessment.training_location in ('gym', 'mixed')
        aliases = {'dumbbells': 'dumbbell', 'دمبل': 'dumbbell'}
        tokens = {aliases.get(token, token) for token in re.split(r'[,،;\s]+', text)}
        return all(aliases.get(self.normalize_text(item.slug), self.normalize_text(item.slug)) in tokens
                   or self.normalize_text(item.name) in tokens for item in required)

    def location_matches(self, exercise):
        return (self.assessment.training_location == 'mixed' or exercise.location == 'both'
                or exercise.location == self.assessment.training_location)

    def focus_matches(self, exercise, focus):
        muscle = exercise.primary_muscle.slug
        pattern = exercise.movement_pattern.slug if exercise.movement_pattern else ''
        if focus == 'push':
            return muscle in FOCUS_MUSCLES['push'] and pattern != 'pull'
        if focus == 'pull':
            return (muscle in FOCUS_MUSCLES['pull'] or (muscle == 'shoulders' and pattern == 'pull')) and pattern != 'push'
        return focus == 'full_body' or muscle in FOCUS_MUSCLES.get(focus, [])

    def describe(self, exercise, focus='full_body'):
        priority = self.normalize_text(self.assessment.focus_area)
        primary = exercise.primary_muscle
        return {
            'difficulty': exercise.difficulty,
            'compound': exercise.compound or exercise.is_compound,
            'goal_match': self.assessment.goal in (exercise.goals or []),
            'focus_match': self.focus_matches(exercise, focus),
            'priority_match': bool(priority and priority in [primary.slug, self.normalize_text(primary.name)]),
            'pattern_match': bool(exercise.movement_pattern and exercise.movement_pattern.slug
                                  in self.profile_data['preferred_patterns']),
            'minutes': exercise.estimated_minutes,
        }

    def score_exercise(self, exercise, focus='full_body'):
        description = self.describe(exercise, focus)
        prediction = self.model.predict(self.profile_data, description)
        if prediction and prediction['score'] is not None:
            return prediction['score']
        return policy_labels(self.profile_data, description, self.profile_data.get('policy'))[0]

    def get_candidates(self, focus='full_body'):
        exercises = ExerciseTemplate.objects.filter(is_active=True).prefetch_related(
            'equipment', 'secondary_muscles', 'restrictions').select_related('primary_muscle', 'movement_pattern')
        candidates = []
        for exercise in exercises:
            if not exercise.has_instructional_media:
                continue
            if exercise.difficulty not in LEVELS or LEVELS.index(exercise.difficulty) > LEVELS.index(self.assessment.level):
                continue
            if not (self.location_matches(exercise) and self.equipment_matches(exercise)
                    and self.focus_matches(exercise, focus) and self.safety.exercise_is_safe(exercise)):
                continue
            candidates.append((self.score_exercise(exercise, focus), exercise))
        return sorted(candidates, key=lambda item: (-item[0], item[1].pk))

    def select(self, count=5, focus='full_body'):
        if count <= 0:
            return []
        candidates = self.get_candidates(focus)
        selected, used = [], set()
        for _, exercise in candidates:
            key = (exercise.movement_pattern_id, exercise.primary_muscle_id)
            if key not in used:
                selected.append(exercise)
                used.add(key)
                if len(selected) == count:
                    return selected
        for _, exercise in candidates:
            if exercise not in selected:
                selected.append(exercise)
                if len(selected) == count:
                    break
        return selected

    def session_candidates(self, focus, usage, session_index):
        """Balance muscle coverage, then let the local model rank eligible alternatives."""
        candidates = self.get_candidates(focus)
        candidates.sort(key=lambda item: (usage.get(item[1].pk, 0), -item[0], item[1].pk))
        groups = {
            'full_body': [('quadriceps','hamstrings','glutes'), ('chest','shoulders'), ('back',), ('core',)],
            'upper': [('chest',), ('back',), ('shoulders',), ('biceps','triceps')],
            'lower': [('quadriceps',), ('hamstrings','glutes'), ('calves',), ('core',)],
            'legs': [('quadriceps',), ('hamstrings','glutes'), ('calves',), ('core',)],
            'push': [('chest',), ('shoulders',), ('triceps',)],
            'pull': [('back',), ('biceps',), ('shoulders',)],
        }.get(focus, [])
        # Change the emphasis of full-body sessions without dropping major muscle groups.
        if focus == 'full_body' and session_index % 2:
            groups = [groups[2], groups[0], groups[1], groups[3]]
        selected = []
        for group in groups:
            match = next((exercise for _, exercise in candidates
                          if exercise.primary_muscle.slug in group and exercise not in selected), None)
            if match:
                selected.append(match)
        used = {(exercise.movement_pattern_id, exercise.primary_muscle_id) for exercise in selected}
        remaining = [exercise for _, exercise in candidates if exercise not in selected]
        for exercise in remaining:
            key = (exercise.movement_pattern_id, exercise.primary_muscle_id)
            if key not in used:
                selected.append(exercise)
                used.add(key)
        selected.extend(exercise for exercise in remaining if exercise not in selected)
        return selected
