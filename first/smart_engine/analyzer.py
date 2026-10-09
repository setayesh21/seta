from .rules import GOAL_RULES, LEVEL_RULES


class FitnessAnalyzer:

    def __init__(self, assessment):
        self.assessment = assessment

    def calculate_bmi(self):
        height = float(self.assessment.height)
        weight = float(self.assessment.weight)

        if height <= 0:
            return None

        height_m = height / 100
        return round(weight / (height_m ** 2), 1)

    def bmi_category(self, bmi):
        if bmi is None:
            return 'نامشخص'

        if bmi < 18.5:
            return 'کمبود وزن'

        if bmi < 25:
            return 'محدوده نرمال'

        if bmi < 30:
            return 'اضافه وزن'

        return 'چاقی'

    def calculate_recovery_score(self):
        score = 100

        sleep = float(self.assessment.sleep_hours if self.assessment.sleep_hours is not None else 7)

        if sleep < 5:
            score -= 25
        elif sleep < 6:
            score -= 18
        elif sleep < 7:
            score -= 10
        elif sleep >= 8:
            score += 3

        stress = self.assessment.stress_level

        if stress == 'high':
            score -= 20
        elif stress == 'medium':
            score -= 10

        activity = self.assessment.daily_activity

        if activity == 'high':
            score -= 8
        elif activity == 'low':
            score += 2

        if self.assessment.has_injury:
            score -= 15

        mobility = (self.assessment.job_mobility or '').lower()

        physical_keywords = [
            'فعال',
            'ایستاده',
            'سنگین',
            'physical',
            'standing',
            'physical_job',
            'standing_job',
        ]

        if any(word in mobility for word in physical_keywords):
            score -= 5

        return max(0, min(score, 100))

    def recovery_level(self, score):
        if score >= 80:
            return 'خوب'

        if score >= 60:
            return 'متوسط'

        return 'نیازمند توجه'

    def calculate_training_capacity(self):
        sessions = int(self.assessment.sessions_per_week or 0)
        minutes = int(self.assessment.session_minutes or 45)
        experience = int(self.assessment.experience_months or 0)

        capacity = sessions * minutes

        if experience < 3:
            capacity *= 0.85
        elif experience < 12:
            capacity *= 1.0
        else:
            capacity *= 1.1

        return round(capacity)

    def calculate_intensity_multiplier(self, recovery_score):
        level = self.assessment.level
        base = LEVEL_RULES.get(level, LEVEL_RULES['beginner'])['intensity']

        if recovery_score < 50:
            base *= 0.80
        elif recovery_score < 65:
            base *= 0.90

        age = int(self.assessment.age)

        if age >= 50:
            base *= 0.90

        if age < 18:
            base *= 0.85

        return round(base, 2)

    def calculate_volume_multiplier(self, recovery_score):
        multiplier = 1.0

        experience = int(self.assessment.experience_months or 0)

        if experience < 3:
            multiplier *= 0.80
        elif experience < 12:
            multiplier *= 0.95

        if recovery_score < 50:
            multiplier *= 0.75
        elif recovery_score < 65:
            multiplier *= 0.88

        return round(multiplier, 2)

    def analyze(self):
        bmi = self.calculate_bmi()
        recovery_score = self.calculate_recovery_score()

        goal = self.assessment.goal
        level = self.assessment.level

        goal_data = GOAL_RULES.get(
            goal,
            GOAL_RULES['beginner']
        )

        level_data = LEVEL_RULES.get(
            level,
            LEVEL_RULES['beginner']
        )

        intensity_multiplier = self.calculate_intensity_multiplier(
            recovery_score
        )

        volume_multiplier = self.calculate_volume_multiplier(
            recovery_score
        )

        summary = (
            f"هدف: {goal_data['name']} | "
            f"سطح: {level_data['name']} | "
            f"ریکاوری: {self.recovery_level(recovery_score)}"
        )

        return {
            'age': self.assessment.age,
            'gender': self.assessment.gender,
            'height': float(self.assessment.height),
            'weight': float(self.assessment.weight),

            'bmi': bmi,
            'bmi_category': self.bmi_category(bmi),

            'goal': goal,
            'goal_name': goal_data['name'],

            'level': level,
            'level_name': level_data['name'],

            'experience_months': self.assessment.experience_months,
            'sessions_per_week': self.assessment.sessions_per_week,
            'session_minutes': self.assessment.session_minutes,

            'training_location': self.assessment.training_location,
            'available_equipment': (
                self.assessment.available_equipment or ''
            ),

            'has_injury': self.assessment.has_injury,
            'injury_description': (
                self.assessment.injury_description or ''
            ),

            'focus_area': self.assessment.focus_area or '',

            'daily_activity': self.assessment.daily_activity,
            'sleep_hours': float(self.assessment.sleep_hours),
            'stress_level': self.assessment.stress_level,
            'job_mobility': self.assessment.job_mobility or '',

            'recovery_score': recovery_score,
            'recovery_level': self.recovery_level(recovery_score),

            'training_capacity': self.calculate_training_capacity(),

            'volume_multiplier': volume_multiplier,
            'intensity_multiplier': intensity_multiplier,

            'preferred_patterns': goal_data['preferred_patterns'],

            'rep_range': goal_data['rep_range'],
            'target_rir': goal_data['rir'],

            'max_exercises': level_data['max_exercises'],
            'base_sets': level_data['base_sets'],

            'summary': summary,
        }
