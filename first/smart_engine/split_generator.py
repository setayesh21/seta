from .rules import SPLIT_RULES
from django.core.exceptions import ValidationError


class SplitGenerator:
    def __init__(self, assessment, recovery_score=100):
        self.assessment = assessment
        self.recovery_score = recovery_score

    def generate(self):
        sessions = max(1, min(int(self.assessment.sessions_per_week or 3), 6))
        preference = self.assessment.training_split or 'auto'
        if preference == 'push_pull_legs' and sessions < 3:
            raise ValidationError('تقسیم سینه، پشت و پا به حداقل سه جلسه نیاز دارد.')
        if preference == 'upper_lower' and sessions < 2:
            raise ValidationError('تقسیم بالاتنه و پایین‌تنه به حداقل دو جلسه نیاز دارد.')
        weekdays = {1: [5], 2: [5, 1], 3: [5, 0, 2], 4: [5, 6, 1, 2],
                    5: [5, 6, 0, 2, 3], 6: [5, 6, 0, 2, 3, 4]}[sessions]
        split_type = preference
        reason = 'تقسیم روزها مطابق انتخاب شما تنظیم شد.'
        if preference == 'auto':
            if sessions <= 2:
                split_type = 'full_body'
                reason = 'با یک یا دو جلسه، تمرین تمام بدن پوشش بیشتری از عضلات می‌دهد.'
            elif sessions == 3:
                novice = self.assessment.level == 'beginner' or self.assessment.experience_months < 6
                if novice or self.recovery_score < 65 or self.assessment.goal in ('beginner', 'strength'):
                    split_type = 'full_body'
                    reason = 'برای سه جلسه و سطح، سابقه، هدف یا ریکاوری شما، جلسات متفاوت تمام بدن پیشنهاد شد.'
                else:
                    split_type = 'upper_lower_full'
                    reason = 'برای سه جلسه و سابقه شما، بالاتنه، پایین‌تنه و تمام بدن انتخاب شد تا عضلات فقط یک‌بار در هفته تمرین نکنند.'
            else:
                split_type = SPLIT_RULES[sessions]['type']
                reason = 'تعداد جلسات شما امکان تقسیم عضلات و فاصله دادن بین جلسات مشابه را فراهم می‌کند.'

        if split_type == 'full_body':
            keys = ['full_body'] * sessions
            titles = [f'تمام بدن {letter}' for letter in 'ABCDEF'[:sessions]]
            name = 'تمام بدن با جلسات متفاوت'
        elif split_type == 'upper_lower_full':
            keys = ['upper', 'lower', 'full_body']
            titles = ['بالاتنه — سینه، پشت و سرشانه', 'پایین‌تنه — پا و سرینی', 'تمام بدن — ترکیبی']
            name = 'بالاتنه / پایین‌تنه / تمام بدن'
        elif split_type == 'upper_lower':
            # A third weekly session adds a second exposure to both halves.
            keys = ['upper', 'lower', 'full_body'] if sessions == 3 else ['upper', 'lower'] * 3
            keys = keys[:sessions]
            titles = [('بالاتنه' if key == 'upper' else 'پایین‌تنه' if key == 'lower' else 'تمام بدن') + f' {i+1}' for i, key in enumerate(keys)]
            name = 'بالاتنه / پایین‌تنه'
        elif split_type == 'upper_lower_plus':
            keys = ['push', 'pull', 'legs', 'upper', 'lower']
            titles = ['سینه، سرشانه و پشت بازو', 'پشت و جلو بازو', 'پا و سرینی', 'بالاتنه — ترکیبی', 'پایین‌تنه — ترکیبی']
            name = 'تقسیم ترکیبی پنج روزه'
        else:
            keys = {3:['push','pull','legs'], 4:['push','pull','legs','full_body'],
                    5:['push','pull','legs','upper','lower'],
                    6:['push','pull','legs','push','pull','legs']}.get(sessions, ['full_body'] * sessions)
            names = {'push':'سینه، سرشانه و پشت بازو', 'pull':'پشت و جلو بازو', 'legs':'پا و سرینی',
                     'upper':'بالاتنه — ترکیبی', 'lower':'پایین‌تنه — ترکیبی', 'full_body':'تمام بدن — ترکیبی'}
            titles = [names[key] + f' {i // 3 + 1}' for i, key in enumerate(keys)]
            name = 'سینه و سرشانه / پشت / پا'
        return {'type': split_type, 'name': name, 'sessions': sessions, 'focuses': titles,
                'focus_keys': keys, 'weekdays': weekdays, 'reason': reason}
