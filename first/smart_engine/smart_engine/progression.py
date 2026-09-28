from datetime import timedelta

from django.utils import timezone

from ..models import WorkoutLog, Exercise


class ProgressionEngine:

    def __init__(self, athlete):
        self.athlete = athlete

    def recent_logs(self, days=28):
        start_date = (
            timezone.now().date()
            - timedelta(days=days)
        )

        return WorkoutLog.objects.filter(
            athlete=self.athlete,
            date__gte=start_date,
        ).select_related(
            'workout_day'
        )

    def completion_rate(self):
        logs = self.recent_logs()

        if not logs.exists():
            return 0

        completed = logs.filter(
            completed=True
        ).count()

        total = logs.count()

        if total == 0:
            return 0

        return round(
            completed / total * 100
        )

    def recommendation(self):
        rate = self.completion_rate()

        if rate >= 90:
            return {
                'action': 'progress',
                'message': (
                    'پایبندی عالیه؛ در صورت اجرای صحیح '
                    'می‌توانی به‌تدریج بار تمرینی را افزایش بدهی.'
                ),
            }

        if rate >= 70:
            return {
                'action': 'maintain',
                'message': (
                    'پایبندی خوبه؛ فعلاً برنامه را حفظ کن '
                    'و روی اجرای صحیح حرکات تمرکز کن.'
                ),
            }

        return {
            'action': 'recover',
            'message': (
                'پایبندی پایین‌تر از حد انتظار است؛ '
                'قبل از افزایش حجم تمرین، نظم جلسات را بهتر کن.'
            ),
        }