from django.core.management.base import BaseCommand
from first.models import ExerciseTemplate, Muscle, MovementPattern, Equipment


class Command(BaseCommand):
    help = 'افزودن حرکات خانگی برای تنوع و پوشش عضلات؛ رسانه باید جداگانه تکمیل شود.'

    def handle(self, *args, **options):
        rows = [
            ('bodyweight-squat','اسکوات وزن بدن','quadriceps','squat','beginner',True,'reps',[],
             'پاها را حدود عرض شانه باز کن. لگن را عقب ببر و زانوها را در راستای پنجه خم کن. در دامنه کنترل‌شده پایین برو و با فشار کف پا برگرد.'),
            ('forward-lunge','لانج وزن بدن','quadriceps','lunge','beginner',True,'reps',[],
             'یک قدم به جلو بگذار. هر دو زانو را با حفظ تعادل خم کن. زانوی جلو را هم‌راستای پنجه نگه دار و با کنترل به وضعیت شروع برگرد. هر دو سمت را تمرین کن.'),
            ('glute-bridge','پل باسن','glutes','hinge','beginner',True,'reps',[],
             'به پشت دراز بکش و زانوها را خم کن. شکم را ثابت نگه دار و با فشار پاشنه لگن را بالا بیاور. کمر را بیش‌ازحد قوس نده و آرام پایین بیاور.'),
            ('single-leg-glute-bridge','پل باسن تک پا','glutes','hinge','intermediate',True,'reps',[],
             'در وضعیت پل باسن، یک پا را بالا نگه دار. لگن را بدون چرخش بالا بیاور و کنترل‌شده پایین ببر. هر دو سمت را تمرین کن.'),
            ('prone-y-raise','بالا آوردن دست‌ها به شکل Y','back','pull','beginner',False,'reps',[],
             'روی شکم قرار بگیر و دست‌ها را به شکل Y باز کن. دست‌ها را کمی از زمین بالا بیاور و شانه‌ها را از گوش دور نگه دار. گردن و کمر را ثابت نگه دار و آرام برگرد.'),
            ('prone-t-raise','بالا آوردن دست‌ها به شکل T','back','pull','beginner',False,'reps',[],
             'روی شکم، دست‌ها را به طرفین باز کن. کتف‌ها را با کنترل جمع کن و دست‌ها را کمی بالا بیاور. گردن را در راستای ستون فقرات نگه دار. این حرکت کنترل پشت و کتف است و جای پارویی مقاومتی را نمی‌گیرد.'),
            ('knee-push-up','شنا روی زانو','chest','push','beginner',True,'reps',[],
             'دست‌ها را کمی بازتر از شانه و زانوها را روی زمین بگذار. خط شانه تا زانو را ثابت نگه دار. سینه را با کنترل پایین ببر و به وضعیت شروع برگرد.'),
            ('wall-push-up','شنا روی دیوار','chest','push','beginner',True,'reps',[],
             'دست‌ها را روی دیوار ثابت در ارتفاع سینه بگذار. بدن را یک‌پارچه به دیوار نزدیک کن و سپس با فشار دست‌ها برگرد. دیوار باید ثابت و بدون لغزش باشد.'),
            ('bird-dog','برد داگ','core','core','beginner',False,'reps',[],
             'چهاردست‌وپا قرار بگیر. دست و پای مخالف را بدون چرخش لگن باز کن. شکم و ستون فقرات را ثابت نگه دار، سپس کنترل‌شده برگرد و سمت دیگر را انجام بده.'),
            ('side-plank','پلانک جانبی','core','core','beginner',False,'time',[],
             'روی پهلو با آرنج زیر شانه قرار بگیر. لگن را بالا نگه دار تا بدن در یک خط باشد. هر دو سمت را با تنفس طبیعی تمرین کن؛ در صورت درد توقف کن.'),
            ('reverse-crunch','کرانچ معکوس','core','core','beginner',False,'reps',[],
             'به پشت دراز بکش و زانوها را خم کن. لگن را بدون تاب دادن پاها کمی از زمین بلند کن. با کنترل پایین بیاور و گردن را آرام نگه دار.'),
            ('banded-row','پارویی با کش','back','pull','beginner',True,'reps',['resistance_band'],
             'کش را به تکیه‌گاه ثابت و مطمئن وصل کن. با تنه ثابت، آرنج‌ها را عقب بکش و کتف‌ها را جمع کن. کش را کنترل‌شده آزاد کن و پیش از تمرین اتصال آن را بررسی کن.'),
            ('dumbbell-romanian-deadlift','ددلیفت رومانیایی دمبل','hamstrings','hinge','beginner',True,'reps',['dumbbell'],
             'دمبل‌ها را نزدیک پاها نگه دار. با خم مختصر زانو، لگن را عقب ببر و ستون فقرات را ثابت نگه دار. تا دامنه کنترل‌شده پایین برو و با حرکت لگن برگرد.'),
        ]
        for slug, name, muscle, pattern, level, compound, prescription, equipment, instructions in rows:
            pattern_object, _ = MovementPattern.objects.get_or_create(slug=pattern, defaults={'name':pattern})
            exercise, created = ExerciseTemplate.objects.get_or_create(slug=slug, defaults={
                'name':name,'primary_muscle':Muscle.objects.get(slug=muscle), 'movement_pattern':pattern_object,
                'difficulty':level,'location':'both','compound':compound,'is_compound':compound,
                'estimated_minutes':4,'prescription_type':prescription,
                'goals':['beginner','muscle','fat_loss','endurance'], 'instructions':instructions,
                'is_active':False})
            if created:
                exercise.equipment.set(Equipment.objects.filter(slug__in=equipment))
            self.stdout.write(f'{slug}: {"created" if created else "preserved"}')
