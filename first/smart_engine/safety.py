class SafetyEngine:

    RESTRICTION_KEYWORDS = {
        'زانو': [
            'زانو',
            'knee',
        ],

        'کمر': [
            'کمر',
            'دیسک',
            'سیاتیک',
            'back',
            'lumbar',
        ],

        'شانه': [
            'شانه',
            'سرشانه',
            'shoulder',
        ],

        'مچ': [
            'مچ',
            'wrist',
        ],

        'آرنج': [
            'آرنج',
            'elbow',
        ],

        'گردن': [
            'گردن',
            'neck',
        ],
    }

    def __init__(self, assessment):
        self.assessment = assessment

    def detect_restrictions(self):
        if not self.assessment.has_injury:
            return []

        text = (
            f"{self.assessment.injury_description or ''} "
            f"{self.assessment.focus_area or ''}"
        ).lower()

        detected = []

        for restriction, keywords in self.RESTRICTION_KEYWORDS.items():
            if any(keyword.lower() in text for keyword in keywords):
                detected.append(restriction)

        return detected

    def exercise_is_safe(self, exercise):
        selected = set(self.assessment.restrictions.values_list('id', flat=True))
        if selected.intersection(item.id for item in exercise.restrictions.all()):
            return False
        detected = self.detect_restrictions()

        if not detected:
            return True

        restriction_names = set()

        for restriction in exercise.restrictions.all():
            restriction_names.add(
                restriction.name.lower()
            )
            restriction_names.add(
                (restriction.slug or '').lower()
            )

        for detected_item in detected:
            keywords = self.RESTRICTION_KEYWORDS[detected_item]
            if any(keyword in name for keyword in keywords for name in restriction_names):
                return False

        return True

    def get_safety_notes(self):
        detected = self.detect_restrictions()

        if not detected:
            return []

        return [
            'به دلیل وجود محدودیت ثبت‌شده، انتخاب حرکات با فیلتر ایمنی انجام شد.',
            'این برنامه جایگزین ارزیابی یا توصیه پزشک و فیزیوتراپیست نیست.',
        ]
