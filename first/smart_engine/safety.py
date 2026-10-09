class SafetyEngine:
    RESTRICTION_KEYWORDS = {
        'knee': ['زانو', 'knee'],
        'back': ['کمر', 'دیسک', 'سیاتیک', 'back', 'lumbar'],
        'shoulder': ['شانه', 'سرشانه', 'shoulder'],
        'wrist': ['مچ', 'wrist'],
        'elbow': ['آرنج', 'elbow'],
        'neck': ['گردن', 'neck'],
    }

    def __init__(self, assessment):
        self.assessment = assessment

    @staticmethod
    def normalize_text(text):
        if not text:
            return ''

        return (
            str(text)
            .lower()
            .replace('ي', 'ی')
            .replace('ك', 'ک')
            .replace('_', ' ')
            .replace('-', ' ')
            .strip()
        )

    def detect_restrictions(self):
        if not self.assessment.has_injury:
            return []

        text = self.normalize_text(
            f'{self.assessment.injury_description or ""} '
            f'{self.assessment.focus_area or ""}'
        )

        detected = []

        for restriction, keywords in self.RESTRICTION_KEYWORDS.items():
            if any(
                self.normalize_text(keyword) in text
                for keyword in keywords
            ):
                detected.append(restriction)

        return detected

    def exercise_is_safe(self, exercise):
        selected = set(self.assessment.restrictions.values_list('id', flat=True))
        if selected.intersection(item.id for item in exercise.restrictions.all()):
            return False
        detected = set(self.detect_restrictions())

        if not detected:
            return True

        for restriction in exercise.restrictions.all():
            values = {
                self.normalize_text(restriction.name),
                self.normalize_text(restriction.slug),
            }

            values.discard('')

            for detected_item in detected:
                aliases = self.RESTRICTION_KEYWORDS[detected_item]

                if any(
                    self.normalize_text(alias) in values
                    for alias in aliases
                ):
                    return False

                # پشتیبانی از slugهایی مانند knee_pain
                if any(
                    self.normalize_text(alias) in value
                    for alias in aliases
                    for value in values
                ):
                    return False

        return True

    def get_safety_notes(self):
        if not self.detect_restrictions():
            return []

        return [
            'به دلیل محدودیت ثبت‌شده، فیلتر محدودیت‌های حرکتی اعمال شده است.',
            'این فیلتر جایگزین ارزیابی پزشک یا فیزیوتراپیست نیست.',
        ]
