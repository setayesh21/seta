from django.core.management.base import BaseCommand

from first.models import (
    Muscle,
    Equipment,
    MovementPattern,
    Restriction,
    ExerciseTemplate,
)


class Command(BaseCommand):
    help = 'ساخت بانک حرکات و اطلاعات پایه MyFit'

    def handle(self, *args, **options):

        self.stdout.write(
            self.style.WARNING(
                'در حال ساخت بانک اطلاعاتی MyFit...'
            )
        )

        # =========================================================
        # عضلات
        # =========================================================

        muscles = {
            'chest': 'سینه',
            'back': 'پشت',
            'shoulders': 'سرشانه',
            'biceps': 'جلو بازو',
            'triceps': 'پشت بازو',
            'quadriceps': 'چهارسر ران',
            'hamstrings': 'همسترینگ',
            'glutes': 'سرینی',
            'calves': 'ساق پا',
            'core': 'عضلات مرکزی',
        }

        muscle_objects = {}

        for slug, name in muscles.items():
            muscle_objects[slug], _ = Muscle.objects.get_or_create(
                slug=slug,
                defaults={
                    'name': name,
                }
            )

        # =========================================================
        # تجهیزات
        # =========================================================

        equipment_data = {
            'bodyweight': 'وزن بدن',
            'dumbbell': 'دمبل',
            'barbell': 'هالتر',
            'bench': 'نیمکت',
            'cable': 'کابل',
            'machine': 'دستگاه',
            'pullup_bar': 'میله بارفیکس',
            'resistance_band': 'کش تمرینی',
            'kettlebell': 'کتل‌بل',
            'ez_bar': 'هالتر EZ',
            'smith_machine': 'اسمیت',
            'leg_press': 'دستگاه پرس پا',
            'lat_pulldown': 'دستگاه لت',
        }

        equipment_objects = {}

        for slug, name in equipment_data.items():
            equipment_objects[slug], _ = Equipment.objects.get_or_create(
                slug=slug,
                defaults={
                    'name': name,
                }
            )

        # =========================================================
        # الگوهای حرکتی
        # =========================================================

        movement_data = {
            'push': 'پوش',
            'pull': 'پول',
            'squat': 'اسکوات',
            'hinge': 'هیپ هینج',
            'carry': 'حمل',
            'lunge': 'لانج',
            'rotation': 'چرخش',
            'isolation': 'ایزوله',
        }

        movement_objects = {}

        for slug, name in movement_data.items():
            movement_objects[slug], _ = MovementPattern.objects.get_or_create(
                slug=slug,
                defaults={
                    'name': name,
                }
            )

        # =========================================================
        # محدودیت‌ها
        # =========================================================

        restriction_data = {
            'knee': 'زانو',
            'back': 'کمر',
            'shoulder': 'شانه',
            'wrist': 'مچ',
            'elbow': 'آرنج',
            'neck': 'گردن',
        }

        restriction_objects = {}

        for slug, name in restriction_data.items():
            restriction_objects[slug], _ = Restriction.objects.get_or_create(
                slug=slug,
                defaults={
                    'name': name,
                }
            )

        # =========================================================
        # حرکات
        # =========================================================

        exercises = [

            # -----------------------------------------------------
            # سینه
            # -----------------------------------------------------

            {
                'name': 'پرس سینه هالتر',
                'slug': 'barbell-bench-press',
                'primary': 'chest',
                'secondary': ['triceps', 'shoulders'],
                'equipment': ['barbell', 'bench'],
                'pattern': 'push',
                'difficulty': 'intermediate',
                'location': 'gym',
                'goals': ['muscle', 'strength', 'mass'],
                'compound': True,
                'unilateral': False,
                'minutes': 8,
                'restrictions': ['shoulder', 'wrist'],
            },

            {
                'name': 'پرس سینه دمبل',
                'slug': 'dumbbell-bench-press',
                'primary': 'chest',
                'secondary': ['triceps', 'shoulders'],
                'equipment': ['dumbbell', 'bench'],
                'pattern': 'push',
                'difficulty': 'beginner',
                'location': 'gym',
                'goals': ['muscle', 'strength', 'mass'],
                'compound': True,
                'unilateral': False,
                'minutes': 8,
                'restrictions': ['shoulder', 'wrist'],
            },

            {
                'name': 'شنا سوئدی',
                'slug': 'push-up',
                'primary': 'chest',
                'secondary': ['triceps', 'shoulders', 'core'],
                'equipment': [],
                'pattern': 'push',
                'difficulty': 'beginner',
                'location': 'both',
                'goals': ['muscle', 'fat_loss', 'endurance', 'beginner'],
                'compound': True,
                'unilateral': False,
                'minutes': 6,
                'restrictions': ['shoulder', 'wrist'],
            },

            {
                'name': 'پرس سینه دستگاه',
                'slug': 'machine-chest-press',
                'primary': 'chest',
                'secondary': ['triceps', 'shoulders'],
                'equipment': ['machine'],
                'pattern': 'push',
                'difficulty': 'beginner',
                'location': 'gym',
                'goals': ['muscle', 'mass', 'beginner'],
                'compound': True,
                'unilateral': False,
                'minutes': 7,
                'restrictions': ['shoulder'],
            },

            # -----------------------------------------------------
            # پشت
            # -----------------------------------------------------

            {
                'name': 'لت پول‌دان',
                'slug': 'lat-pulldown',
                'primary': 'back',
                'secondary': ['biceps'],
                'equipment': ['lat_pulldown'],
                'pattern': 'pull',
                'difficulty': 'beginner',
                'location': 'gym',
                'goals': ['muscle', 'mass', 'beginner'],
                'compound': True,
                'unilateral': False,
                'minutes': 7,
                'restrictions': ['shoulder'],
            },

            {
                'name': 'بارفیکس',
                'slug': 'pull-up',
                'primary': 'back',
                'secondary': ['biceps', 'core'],
                'equipment': ['pullup_bar'],
                'pattern': 'pull',
                'difficulty': 'advanced',
                'location': 'both',
                'goals': ['muscle', 'strength', 'endurance'],
                'compound': True,
                'unilateral': False,
                'minutes': 7,
                'restrictions': ['shoulder', 'elbow'],
            },

            {
                'name': 'قایقی کابل',
                'slug': 'cable-row',
                'primary': 'back',
                'secondary': ['biceps'],
                'equipment': ['cable'],
                'pattern': 'pull',
                'difficulty': 'beginner',
                'location': 'gym',
                'goals': ['muscle', 'mass', 'beginner'],
                'compound': True,
                'unilateral': False,
                'minutes': 7,
                'restrictions': ['back'],
            },

            {
                'name': 'پارویی دمبل',
                'slug': 'one-arm-dumbbell-row',
                'primary': 'back',
                'secondary': ['biceps'],
                'equipment': ['dumbbell', 'bench'],
                'pattern': 'pull',
                'difficulty': 'intermediate',
                'location': 'gym',
                'goals': ['muscle', 'strength', 'mass'],
                'compound': True,
                'unilateral': True,
                'minutes': 7,
                'restrictions': ['back', 'shoulder'],
            },

            # -----------------------------------------------------
            # سرشانه
            # -----------------------------------------------------

            {
                'name': 'پرس سرشانه دمبل',
                'slug': 'dumbbell-shoulder-press',
                'primary': 'shoulders',
                'secondary': ['triceps'],
                'equipment': ['dumbbell', 'bench'],
                'pattern': 'push',
                'difficulty': 'intermediate',
                'location': 'gym',
                'goals': ['muscle', 'strength', 'mass'],
                'compound': True,
                'unilateral': False,
                'minutes': 7,
                'restrictions': ['shoulder'],
            },

            {
                'name': 'نشر جانب دمبل',
                'slug': 'dumbbell-lateral-raise',
                'primary': 'shoulders',
                'secondary': [],
                'equipment': ['dumbbell'],
                'pattern': 'isolation',
                'difficulty': 'beginner',
                'location': 'gym',
                'goals': ['muscle', 'mass'],
                'compound': False,
                'unilateral': False,
                'minutes': 5,
                'restrictions': ['shoulder'],
            },

            {
                'name': 'فیس پول',
                'slug': 'face-pull',
                'primary': 'shoulders',
                'secondary': ['back'],
                'equipment': ['cable'],
                'pattern': 'pull',
                'difficulty': 'beginner',
                'location': 'gym',
                'goals': ['muscle', 'beginner'],
                'compound': False,
                'unilateral': False,
                'minutes': 5,
                'restrictions': [],
            },

            # -----------------------------------------------------
            # جلو بازو
            # -----------------------------------------------------

            {
                'name': 'جلو بازو دمبل',
                'slug': 'dumbbell-biceps-curl',
                'primary': 'biceps',
                'secondary': [],
                'equipment': ['dumbbell'],
                'pattern': 'isolation',
                'difficulty': 'beginner',
                'location': 'gym',
                'goals': ['muscle', 'mass', 'beginner'],
                'compound': False,
                'unilateral': False,
                'minutes': 5,
                'restrictions': ['elbow', 'wrist'],
            },

            {
                'name': 'جلو بازو هالتر',
                'slug': 'barbell-biceps-curl',
                'primary': 'biceps',
                'secondary': [],
                'equipment': ['barbell'],
                'pattern': 'isolation',
                'difficulty': 'intermediate',
                'location': 'gym',
                'goals': ['muscle', 'mass'],
                'compound': False,
                'unilateral': False,
                'minutes': 5,
                'restrictions': ['elbow', 'wrist'],
            },

            # -----------------------------------------------------
            # پشت بازو
            # -----------------------------------------------------

            {
                'name': 'پشت بازو سیم‌کش',
                'slug': 'cable-triceps-pushdown',
                'primary': 'triceps',
                'secondary': [],
                'equipment': ['cable'],
                'pattern': 'push',
                'difficulty': 'beginner',
                'location': 'gym',
                'goals': ['muscle', 'mass', 'beginner'],
                'compound': False,
                'unilateral': False,
                'minutes': 5,
                'restrictions': ['elbow'],
            },

            {
                'name': 'پشت بازو دمبل بالای سر',
                'slug': 'dumbbell-overhead-triceps-extension',
                'primary': 'triceps',
                'secondary': [],
                'equipment': ['dumbbell'],
                'pattern': 'push',
                'difficulty': 'intermediate',
                'location': 'gym',
                'goals': ['muscle', 'mass'],
                'compound': False,
                'unilateral': False,
                'minutes': 5,
                'restrictions': ['elbow', 'shoulder'],
            },

            # -----------------------------------------------------
            # چهارسر ران
            # -----------------------------------------------------

            {
                'name': 'اسکوات هالتر',
                'slug': 'barbell-squat',
                'primary': 'quadriceps',
                'secondary': ['glutes', 'core'],
                'equipment': ['barbell'],
                'pattern': 'squat',
                'difficulty': 'advanced',
                'location': 'gym',
                'goals': ['muscle', 'strength', 'mass'],
                'compound': True,
                'unilateral': False,
                'minutes': 9,
                'restrictions': ['knee', 'back'],
            },

            {
                'name': 'گابلت اسکوات',
                'slug': 'goblet-squat',
                'primary': 'quadriceps',
                'secondary': ['glutes', 'core'],
                'equipment': ['dumbbell'],
                'pattern': 'squat',
                'difficulty': 'beginner',
                'location': 'gym',
                'goals': ['muscle', 'fat_loss', 'beginner'],
                'compound': True,
                'unilateral': False,
                'minutes': 7,
                'restrictions': ['knee', 'back'],
            },

            {
                'name': 'پرس پا',
                'slug': 'leg-press',
                'primary': 'quadriceps',
                'secondary': ['glutes'],
                'equipment': ['leg_press'],
                'pattern': 'squat',
                'difficulty': 'beginner',
                'location': 'gym',
                'goals': ['muscle', 'mass', 'strength'],
                'compound': True,
                'unilateral': False,
                'minutes': 8,
                'restrictions': ['knee', 'back'],
            },

            # -----------------------------------------------------
            # همسترینگ
            # -----------------------------------------------------

            {
                'name': 'ددلیفت رومانیایی',
                'slug': 'romanian-deadlift',
                'primary': 'hamstrings',
                'secondary': ['glutes', 'back'],
                'equipment': ['barbell'],
                'pattern': 'hinge',
                'difficulty': 'intermediate',
                'location': 'gym',
                'goals': ['muscle', 'strength', 'mass'],
                'compound': True,
                'unilateral': False,
                'minutes': 8,
                'restrictions': ['back'],
            },

            {
                'name': 'پشت پا دستگاه',
                'slug': 'lying-leg-curl',
                'primary': 'hamstrings',
                'secondary': [],
                'equipment': ['machine'],
                'pattern': 'isolation',
                'difficulty': 'beginner',
                'location': 'gym',
                'goals': ['muscle', 'mass', 'beginner'],
                'compound': False,
                'unilateral': False,
                'minutes': 6,
                'restrictions': [],
            },

            # -----------------------------------------------------
            # باسن
            # -----------------------------------------------------

            {
                'name': 'هیپ تراست',
                'slug': 'barbell-hip-thrust',
                'primary': 'glutes',
                'secondary': ['hamstrings'],
                'equipment': ['barbell', 'bench'],
                'pattern': 'hinge',
                'difficulty': 'intermediate',
                'location': 'gym',
                'goals': ['muscle', 'mass'],
                'compound': True,
                'unilateral': False,
                'minutes': 8,
                'restrictions': ['back'],
            },

            {
                'name': 'لانج دمبل',
                'slug': 'dumbbell-lunge',
                'primary': 'glutes',
                'secondary': ['quadriceps', 'hamstrings'],
                'equipment': ['dumbbell'],
                'pattern': 'lunge',
                'difficulty': 'intermediate',
                'location': 'gym',
                'goals': ['muscle', 'fat_loss', 'endurance'],
                'compound': True,
                'unilateral': True,
                'minutes': 7,
                'restrictions': ['knee'],
            },

            # -----------------------------------------------------
            # ساق
            # -----------------------------------------------------

            {
                'name': 'ساق پا ایستاده',
                'slug': 'standing-calf-raise',
                'primary': 'calves',
                'secondary': [],
                'equipment': [],
                'pattern': 'isolation',
                'difficulty': 'beginner',
                'location': 'both',
                'goals': ['muscle', 'mass', 'beginner'],
                'compound': False,
                'unilateral': False,
                'minutes': 5,
                'restrictions': [],
            },

            {
                'name': 'ساق پا دستگاه',
                'slug': 'machine-calf-raise',
                'primary': 'calves',
                'secondary': [],
                'equipment': ['machine'],
                'pattern': 'isolation',
                'difficulty': 'beginner',
                'location': 'gym',
                'goals': ['muscle', 'mass'],
                'compound': False,
                'unilateral': False,
                'minutes': 5,
                'restrictions': [],
            },

            # -----------------------------------------------------
            # Core
            # -----------------------------------------------------

            {
                'name': 'پلانک',
                'slug': 'plank',
                'primary': 'core',
                'secondary': [],
                'equipment': [],
                'pattern': 'carry',
                'difficulty': 'beginner',
                'location': 'both',
                'goals': ['fat_loss', 'endurance', 'beginner'],
                'compound': False,
                'unilateral': False,
                'minutes': 5,
                'restrictions': [],
            },

            {
                'name': 'ددباگ',
                'slug': 'dead-bug',
                'primary': 'core',
                'secondary': [],
                'equipment': [],
                'pattern': 'rotation',
                'difficulty': 'beginner',
                'location': 'both',
                'goals': ['beginner', 'endurance'],
                'compound': False,
                'unilateral': True,
                'minutes': 5,
                'restrictions': [],
            },

            {
                'name': 'پالوف پرس',
                'slug': 'pallof-press',
                'primary': 'core',
                'secondary': ['shoulders'],
                'equipment': ['cable'],
                'pattern': 'rotation',
                'difficulty': 'intermediate',
                'location': 'gym',
                'goals': ['strength', 'endurance'],
                'compound': False,
                'unilateral': True,
                'minutes': 5,
                'restrictions': [],
            },
        ]

        created_count = 0
        updated_count = 0

        # =========================================================
        # ساخت ExerciseTemplate
        # =========================================================

        for data in exercises:

            exercise, created = ExerciseTemplate.objects.update_or_create(
                slug=data['slug'],
                defaults={
                    'name': data['name'],

                    'primary_muscle': muscle_objects[
                        data['primary']
                    ],

                    'movement_pattern': movement_objects[
                        data['pattern']
                    ],

                    'difficulty': data['difficulty'],
                    'location': data['location'],
                    'goals': data['goals'],

                    'compound': data['compound'],
                    'unilateral': data['unilateral'],

                    'estimated_minutes': data['minutes'],

                    'is_active': True,
                }
            )

            exercise.secondary_muscles.set(
                [
                    muscle_objects[muscle]
                    for muscle in data['secondary']
                ]
            )

            exercise.equipment.set(
                [
                    equipment_objects[item]
                    for item in data['equipment']
                ]
            )

            exercise.restrictions.set(
                [
                    restriction_objects[item]
                    for item in data['restrictions']
                ]
            )

            if created:
                created_count += 1
            else:
                updated_count += 1

        # =========================================================
        # پایان
        # =========================================================

        total = ExerciseTemplate.objects.filter(
            is_active=True
        ).count()

        self.stdout.write('')

        self.stdout.write(
            self.style.SUCCESS(
                'بانک اطلاعاتی MyFit با موفقیت ساخته شد.'
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                f'حرکت جدید: {created_count}'
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                f'حرکت به‌روزرسانی‌شده: {updated_count}'
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                f'تعداد کل حرکات فعال: {total}'
            )
        )