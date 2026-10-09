"""Offline imitation training, not a dataset of expert-approved or observed outcomes."""
import hashlib
import json
import random
import time
from pathlib import Path

from .ml_model import FEATURES, GOALS, LEVELS, feature_vector, predict_tree
from .rules import FOCUS_MUSCLES, GOAL_RULES
from .policy import default_policy, policy_hash

DATA_DIR = Path(__file__).parent / 'data'


def policy_labels(profile, exercise, policy=None):
    """Version 1 conservative product policy; these targets are explicitly synthetic."""
    policy = policy or default_policy()
    weights = policy['ranking']
    rule = policy['goals'][profile['goal']]
    score = (weights['goal'] * exercise['goal_match'] + weights['level'] * (exercise['difficulty'] == profile['level'])
             + weights['focus'] * exercise['focus_match'] + weights['priority'] * exercise['priority_match']
             + weights['pattern'] * exercise['pattern_match'] + weights['compound'] * exercise['compound'])
    sets = rule['sets_' + profile['level']]
    if exercise['compound'] and profile['level'] != 'beginner':
        sets += 1
    if profile['experience_months'] < 3 or profile['recovery_score'] < 65 or profile['age'] >= 60:
        sets = max(1, sets - 1)
    if profile['recovery_score'] < 50:
        sets = min(sets, 2)
    low, high = rule['rep_min'], rule['rep_max']
    reps = round((low + high) / 2) if exercise['compound'] else high
    rest = rule['rest_compound'] if exercise['compound'] else rule['rest_isolation']
    if profile['recovery_score'] < 65:
        rest = min(180, rest + 15)
    return score, [sets, reps, rest]


def export_tree(model):
    tree = model.tree_
    return {'left': tree.children_left.tolist(), 'right': tree.children_right.tolist(),
            'features': tree.feature.tolist(), 'thresholds': tree.threshold.tolist(),
            'values': tree.value[:, :, 0].tolist()}


def train(profiles=3000, seed=42, policy=None):
    import numpy as np
    import sklearn
    from sklearn.tree import DecisionTreeRegressor

    started = time.perf_counter()
    policy = policy or default_policy()
    rng = random.Random(seed)
    raw = (DATA_DIR / 'exercise_features.json').read_bytes()
    catalog = json.loads(raw)
    rng.shuffle(catalog)
    split = int(len(catalog) * .8)
    known, unseen = catalog[:split], catalog[split:]
    train_rows, test_rows, novel_rows = [], [], []
    for index in range(profiles):
        profile = {'goal': rng.choice(GOALS), 'level': rng.choice(LEVELS),
                   'experience_months': rng.choice([0, 1, 2, 3, 6, 12, 24, 60, 120]),
                   'sessions_per_week': rng.randint(1, 6), 'session_minutes': rng.choice([15, 30, 45, 60, 90, 120]),
                   'recovery_score': rng.randint(30, 100), 'age': rng.randint(18, 80)}
        focus = rng.choice(list(FOCUS_MUSCLES))
        priority = rng.choice(catalog)['muscle'] if rng.random() < .5 else ''
        held_out = index % 5 == 0
        for source, target in [(known, test_rows if held_out else train_rows)] + ([(unseen, novel_rows)] if held_out else []):
            for item in rng.sample(source, min(16, len(source))):
                exercise = {'difficulty': item['difficulty'], 'compound': item['compound'],
                    'minutes': item['minutes'], 'goal_match': profile['goal'] in item['policy_goals'],
                    'focus_match': focus == 'full_body' or item['muscle'] in FOCUS_MUSCLES[focus],
                    'priority_match': item['muscle'] == priority,
                    'pattern_match': item['pattern'] in GOAL_RULES[profile['goal']]['preferred_patterns']}
                score, dose = policy_labels(profile, exercise, policy)
                target.append((feature_vector(profile, exercise), score, dose, index, item['id']))

    x = np.array([row[0] for row in train_rows])
    rank = DecisionTreeRegressor(max_depth=14, min_samples_leaf=4, random_state=seed).fit(x, [r[1] for r in train_rows])
    dose = DecisionTreeRegressor(max_depth=12, min_samples_leaf=4, random_state=seed).fit(x, [r[2] for r in train_rows])
    trees = {'rank': export_tree(rank), 'dose': export_tree(dose)}

    def evaluate(rows):
        values = np.array([r[0] for r in rows])
        rank_predictions = rank.predict(values)
        dose_predictions = dose.predict(values)
        groups = {}
        for row, prediction in zip(rows, rank_predictions):
            groups.setdefault(row[3], []).append((row[4], row[1], float(prediction)))
        agreements = []
        for group in groups.values():
            expected = {item[0] for item in sorted(group, key=lambda item: (-item[1], item[0]))[:3]}
            actual = {item[0] for item in sorted(group, key=lambda item: (-item[2], item[0]))[:3]}
            agreements.append(len(expected & actual) / len(expected))
        error = np.mean(np.abs(dose_predictions - np.array([r[2] for r in rows])), axis=0)
        # Verify every held-out prediction survives the stdlib JSON export unchanged.
        json_error = 0.0
        for row, expected_rank, expected_dose in zip(rows, rank_predictions, dose_predictions):
            json_error = max(json_error, abs(predict_tree(trees['rank'], row[0])[0] - expected_rank),
                             max(abs(a - b) for a, b in zip(predict_tree(trees['dose'], row[0]), expected_dose)))
        return {'rows': len(rows), 'top3_agreement': float(np.mean(agreements)),
                'score_mae': float(np.mean(np.abs(rank_predictions - [r[1] for r in rows]))),
                'sets_mae': float(error[0]), 'reps_mae': float(error[1]), 'rest_seconds_mae': float(error[2]),
                'json_max_error': json_error}

    metrics = {'held_out_profiles': evaluate(test_rows), 'held_out_profiles_and_exercises': evaluate(novel_rows)}
    enabled = {
        'rank': all(m['top3_agreement'] >= .85 and m['json_max_error'] < 1e-9 for m in metrics.values()),
        'dose': all(m['sets_mae'] <= .5 and m['reps_mae'] <= 2 and m['rest_seconds_mae'] <= 15
                    and m['json_max_error'] < 1e-9 for m in metrics.values()),
    }
    data = {'schema': 1, 'version': 'local-tree-1.1-' + policy_hash(policy)[:8], 'features': FEATURES, 'enabled': enabled,
            'policy_hash': policy_hash(policy), 'policy': policy,
            'training_origin': 'synthetic_policy_labels_public_exercise_features', 'seed': seed,
            'policy_version': 1, 'profiles': profiles, 'training_rows': len(train_rows),
            'training_exercises': len(known), 'held_out_exercises': len(unseen),
            'catalog_sha256': hashlib.sha256(raw).hexdigest(), 'sklearn_version': sklearn.__version__,
            'metrics': metrics, **trees}
    output = DATA_DIR / 'workout_model.json'
    content = json.dumps(data, separators=(',', ':'), allow_nan=False)
    temporary = output.with_suffix('.tmp')
    temporary.write_text(content, encoding='utf-8')
    temporary.replace(output)
    # Reproducible training rows kept separately for audit; never needed during a request.
    with (DATA_DIR / 'training_samples.jsonl').open('w', encoding='utf-8') as stream:
        for row in train_rows:
            stream.write(json.dumps({'x': row[0], 'score': row[1], 'dose': row[2],
                                     'synthetic_profile': row[3], 'public_exercise': row[4]}) + '\n')
    benchmark_start = time.perf_counter()
    for _ in range(10000):
        predict_tree(trees['rank'], train_rows[0][0])
        predict_tree(trees['dose'], train_rows[0][0])
    report = {key: value for key, value in data.items() if key not in ['rank', 'dose']}
    report.update(model_bytes=len(content.encode()), training_seconds=round(time.perf_counter() - started, 3),
                  inference_pair_ms=round((time.perf_counter() - benchmark_start) / 10, 4),
                  limitation='Imitation of synthetic policy labels, not clinical or real-world outcome validation.')
    (DATA_DIR / 'training_report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    return report
