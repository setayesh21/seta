"""Small trained trees exported as JSON. Runtime has no ML package or network dependency."""
import json
import math
from pathlib import Path
from .policy import default_policy, policy_hash

MODEL_PATH = Path(__file__).parent / 'data' / 'workout_model.json'
GOALS = ['muscle', 'fat_loss', 'strength', 'mass', 'endurance', 'beginner']
LEVELS = ['beginner', 'intermediate', 'advanced']
FEATURES = ['goal', 'level', 'experience_months', 'sessions', 'minutes', 'recovery',
            'age', 'difficulty', 'compound', 'goal_match', 'focus_match', 'priority_match',
            'pattern_match', 'exercise_minutes']


def feature_vector(profile, exercise):
    return [GOALS.index(profile['goal']), LEVELS.index(profile['level']),
            profile['experience_months'], profile['sessions_per_week'], profile['session_minutes'],
            profile['recovery_score'], profile['age'], LEVELS.index(exercise['difficulty']),
            int(exercise['compound']), int(exercise['goal_match']), int(exercise['focus_match']),
            int(exercise['priority_match']), int(exercise['pattern_match']), exercise['minutes']]


def predict_tree(tree, values):
    node = 0
    for _ in range(len(tree['left'])):
        if tree['left'][node] == -1:
            return tree['values'][node]
        node = tree['left'][node] if values[tree['features'][node]] <= tree['thresholds'][node] else tree['right'][node]
    raise ValueError('Invalid tree cycle')


class LocalWorkoutModel:
    def __init__(self, policy=None, model_enabled=True, ranking_enabled=True, dose_enabled=True):
        self.data = None
        self.fallback_reason = ''
        if not model_enabled:
            self.fallback_reason = 'disabled_by_admin'
            return
        try:
            data = json.loads(Path(MODEL_PATH).read_text(encoding='utf-8'))
            if data['schema'] != 1 or data['features'] != FEATURES:
                raise ValueError('Incompatible feature schema')
            if data.get('policy_hash') != policy_hash(policy or default_policy()):
                self.fallback_reason = 'policy_changed_requires_training'
                return
            for name in ['rank', 'dose']:
                tree = data[name]
                size = len(tree['left'])
                if not 1 <= size <= 20000 or any(len(tree[key]) != size for key in ['right', 'features', 'thresholds', 'values']):
                    raise ValueError('Invalid tree size')
                for i, child in enumerate(tree['left']):
                    if child != -1 and not (i < child < size and i < tree['right'][i] < size and 0 <= tree['features'][i] < len(FEATURES)):
                        raise ValueError('Invalid tree structure')
                    expected = 1 if name == 'rank' else 3
                    if len(tree['values'][i]) != expected or not all(math.isfinite(v) for v in tree['values'][i]):
                        raise ValueError('Invalid tree output')
            self.data = data
            self.data['enabled']['rank'] = self.data['enabled']['rank'] and ranking_enabled
            self.data['enabled']['dose'] = self.data['enabled']['dose'] and dose_enabled
            if not any(self.data['enabled'].values()):
                self.fallback_reason = 'model_roles_disabled'
        except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
            self.fallback_reason = type(exc).__name__

    @property
    def version(self):
        return self.data['version'] if self.data else 'rules-2.0'

    def predict(self, profile, exercise):
        if not self.data:
            return None
        try:
            values = feature_vector(profile, exercise)
            if not all(math.isfinite(v) for v in values):
                raise ValueError('Non-finite input')
            rank = predict_tree(self.data['rank'], values)[0] if self.data['enabled']['rank'] else None
            dose = predict_tree(self.data['dose'], values) if self.data['enabled']['dose'] else None
            return {'score': rank, 'dose': dose}
        except (ValueError, KeyError, TypeError, IndexError) as exc:
            self.fallback_reason = type(exc).__name__
            return None
