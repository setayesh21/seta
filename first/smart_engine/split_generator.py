from .rules import SPLIT_RULES


class SplitGenerator:

    def __init__(self, assessment):
        self.assessment = assessment

    def generate(self):
        sessions = int(
            self.assessment.sessions_per_week or 3
        )

        sessions = max(2, min(sessions, 6))

        rule = SPLIT_RULES[sessions]

        # سه جلسه برای مبتدی‌ها بهتر است فول‌بادی بماند.
        if sessions == 3:
            if self.assessment.level == 'beginner':
                split_type = 'full_body'
                split_name = 'فول بادی'
            else:
                split_type = 'full_body'
                split_name = 'فول بادی پیشرفته'
        else:
            split_type = rule['type']
            split_name = rule['name']

        return {
            'type': split_type,
            'name': split_name,
            'sessions': sessions,
            'focuses': rule['focuses'],
            'weekdays': rule['weekdays'],
        }