#rules.py
GOAL_RULES = {
    'muscle': {
        'name': 'عضله‌سازی',
        'preferred_patterns': [
            'push',
            'pull',
            'squat',
            'hinge',
            'carry',
        ],
        'rep_range': (8, 12),
        'rir': 2,
    },

    'fat_loss': {
        'name': 'چربی‌سوزی',
        'preferred_patterns': [
            'squat',
            'push',
            'pull',
            'carry',
        ],
        'rep_range': (10, 15),
        'rir': 2,
    },

    'strength': {
        'name': 'افزایش قدرت',
        'preferred_patterns': [
            'push',
            'pull',
            'squat',
            'hinge',
        ],
        'rep_range': (4, 8),
        'rir': 2,
    },

    'mass': {
        'name': 'افزایش حجم',
        'preferred_patterns': [
            'push',
            'pull',
            'squat',
            'hinge',
        ],
        'rep_range': (8, 12),
        'rir': 2,
    },

    'endurance': {
        'name': 'افزایش استقامت',
        'preferred_patterns': [
            'push',
            'pull',
            'squat',
            'carry',
        ],
        'rep_range': (12, 20),
        'rir': 3,
    },

    'beginner': {
        'name': 'شروع از صفر',
        'preferred_patterns': [
            'push',
            'pull',
            'squat',
            'hinge',
        ],
        'rep_range': (8, 12),
        'rir': 3,
    },
}


LEVEL_RULES = {
    'beginner': {
        'name': 'مبتدی',
        'max_exercises': 5,
        'base_sets': 2,
        'intensity': 0.70,
    },

    'intermediate': {
        'name': 'متوسط',
        'max_exercises': 7,
        'base_sets': 3,
        'intensity': 0.78,
    },

    'advanced': {
        'name': 'پیشرفته',
        'max_exercises': 8,
        'base_sets': 3,
        'intensity': 0.85,
    },
}


SPLIT_RULES = {
    2: {
        'type': 'full_body',
        'name': 'فول بادی',
        'focuses': ['فول بادی A', 'فول بادی B'],
        'weekdays': [0, 3],
    },

    3: {
        'type': 'full_body',
        'name': 'فول بادی',
        'focuses': ['فول بادی A', 'فول بادی B', 'فول بادی C'],
        'weekdays': [0, 2, 4],
    },

    4: {
        'type': 'upper_lower',
        'name': 'بالا تنه / پایین تنه',
        'focuses': [
            'بالاتنه A',
            'پایین‌تنه A',
            'بالاتنه B',
            'پایین‌تنه B',
        ],
        'weekdays': [0, 1, 3, 4],
    },

    5: {
        'type': 'upper_lower_plus',
        'name': 'اسپلیت ترکیبی',
        'focuses': [
            'پوش',
            'پول',
            'پا',
            'بالاتنه',
            'پایین‌تنه',
        ],
        'weekdays': [0, 1, 2, 4, 5],
    },

    6: {
        'type': 'push_pull_legs',
        'name': 'پوش / پول / لگ',
        'focuses': [
            'پوش',
            'پول',
            'پا',
            'پوش',
            'پول',
            'پا',
        ],
        'weekdays': [0, 1, 2, 3, 5, 6],
    },
}


FOCUS_MUSCLES = {
    'upper': [
        'chest',
        'back',
        'shoulders',
        'biceps',
        'triceps',
    ],

    'lower': [
        'quadriceps',
        'hamstrings',
        'glutes',
        'calves',
        'core',
    ],

    'push': [
        'chest',
        'shoulders',
        'triceps',
    ],

    'pull': [
        'back',
        'biceps',
    ],

    'legs': [
        'quadriceps',
        'hamstrings',
        'glutes',
        'calves',
        'core',
    ],

    'full_body': [
        'chest',
        'back',
        'shoulders',
        'quadriceps',
        'hamstrings',
        'glutes',
    ],
}
