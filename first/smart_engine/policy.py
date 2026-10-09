import hashlib
import json

from .rules import GOAL_RULES


def default_policy():
    return {'goals': {goal: {'rep_min': rule['rep_range'][0], 'rep_max': rule['rep_range'][1],
        'sets_beginner': 2, 'sets_intermediate': 3, 'sets_advanced': 3,
        'rest_compound': 180 if goal == 'strength' else 120, 'rest_isolation': 75}
        for goal, rule in GOAL_RULES.items()},
        'ranking': {'goal': 30, 'level': 20, 'focus': 15, 'priority': 15, 'pattern': 10, 'compound': 5}}


def policy_hash(policy):
    return hashlib.sha256(json.dumps(policy, sort_keys=True).encode()).hexdigest()
