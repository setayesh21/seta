from django import forms

from .models import Assessment, ExerciseTemplate, Muscle, WorkoutEngineSettings
from .smart_engine.policy import default_policy


class AssessmentForm(forms.ModelForm):
    age = forms.IntegerField(label='سن', min_value=18, max_value=90)
    gender = forms.ChoiceField(label='جنسیت', choices=[('female', 'زن'), ('male', 'مرد')])
    height = forms.IntegerField(label='قد', min_value=100, max_value=250)
    weight = forms.DecimalField(label='وزن', min_value=30, max_value=250, decimal_places=2)
    experience_months = forms.IntegerField(label='سابقه تمرین', min_value=0, max_value=600, initial=0)
    sessions_per_week = forms.IntegerField(label='روزهای تمرین در هفته', min_value=1, max_value=6)
    session_minutes = forms.IntegerField(label='زمان هر جلسه', min_value=15, max_value=180, initial=45)
    sleep_hours = forms.DecimalField(label='ساعت خواب', min_value=0, max_value=16, decimal_places=1, initial=7)
    daily_activity = forms.ChoiceField(label='فعالیت روزانه', choices=[('low', 'کم'), ('medium', 'متوسط'), ('high', 'زیاد')])
    stress_level = forms.ChoiceField(label='استرس', choices=[('low', 'کم'), ('medium', 'متوسط'), ('high', 'زیاد')])
    available_equipment = forms.ChoiceField(label='امکانات تمرین', required=False, choices=[
        ('none', 'بدون وسیله'), ('dumbbells', 'دمبل'), ('full_gym', 'باشگاه مجهز'), ('custom', 'وسایل انتخاب‌شده'),
    ])

    class Meta:
        model = Assessment
        fields = ['age', 'gender', 'height', 'weight', 'goal', 'level', 'experience_months',
                  'sessions_per_week', 'training_split', 'training_location', 'available_equipment', 'equipment',
                  'session_minutes', 'has_injury', 'injury_description', 'restrictions',
                  'focus_area', 'daily_activity', 'sleep_hours', 'job_mobility', 'stress_level']
        widgets = {'equipment': forms.CheckboxSelectMultiple, 'restrictions': forms.CheckboxSelectMultiple}
        labels = {'equipment': 'وسایل دقیق در دسترس', 'restrictions': 'محدودیت‌های ثبت‌شده',
                  'goal': 'هدف', 'level': 'سطح تمرین', 'focus_area': 'ناحیه اولویت‌دار'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['focus_area'] = forms.ChoiceField(label='ناحیه اولویت‌دار', required=False,
            choices=[('', 'تمام بدن')] + list(Muscle.objects.values_list('slug', 'name')))
        self.fields['job_mobility'] = forms.ChoiceField(label='نوع شغل', required=False, choices=[
            ('desk_job', 'نشسته'), ('standing_job', 'ایستاده'), ('physical_job', 'کار بدنی')])
        for field in self.fields.values():
            if not isinstance(field.widget, forms.CheckboxSelectMultiple):
                field.widget.attrs['class'] = 'assess-text-input'
        self.fields['weight'].widget.attrs['step'] = '0.01'
        self.fields['sleep_hours'].widget.attrs['step'] = '0.1'
        self.fields['training_split'].required = False

    def clean_training_split(self):
        return self.cleaned_data.get('training_split') or 'auto'

    def clean(self):
        data = super().clean()
        if data.get('has_injury') and not data.get('injury_description', '').strip():
            self.add_error('injury_description', 'محدودیت یا آسیب را توضیح بدهید.')
        days = data.get('sessions_per_week', 0)
        if data.get('training_split') == 'push_pull_legs' and days < 3:
            self.add_error('training_split', 'این تقسیم به حداقل سه جلسه در هفته نیاز دارد.')
        if data.get('training_split') == 'upper_lower' and days < 2:
            self.add_error('training_split', 'تقسیم بالاتنه و پایین‌تنه به حداقل دو جلسه نیاز دارد.')
        return data


class ExerciseTemplateForm(forms.ModelForm):
    goals = forms.MultipleChoiceField(label='هدف‌های مناسب', choices=Assessment.GOAL_CHOICES, required=False,
                                     widget=forms.CheckboxSelectMultiple)
    estimated_minutes = forms.IntegerField(label='حداقل زمان حرکت (دقیقه)', min_value=1, max_value=60, initial=5)

    class Meta:
        model = ExerciseTemplate
        fields = ['name', 'slug', 'description', 'instructions', 'tips', 'primary_muscle',
                  'secondary_muscles', 'equipment', 'movement_pattern', 'restrictions',
                  'difficulty', 'location', 'goals', 'compound', 'unilateral',
                  'estimated_minutes', 'prescription_type', 'image', 'video', 'demo_gif', 'media_attribution', 'is_active']
        labels = {'name': 'نام حرکت', 'slug': 'شناسه انگلیسی یکتا', 'description': 'توضیح',
                  'instructions': 'روش اجرا', 'tips': 'نکات اجرا', 'primary_muscle': 'عضله اصلی',
                  'secondary_muscles': 'عضلات فرعی', 'equipment': 'همه وسایل لازم',
                  'movement_pattern': 'الگوی حرکت', 'restrictions': 'محدودیت‌های ناسازگار',
                  'difficulty': 'سطح', 'location': 'محل اجرا', 'compound': 'چندمفصلی',
                  'unilateral': 'یک‌طرفه', 'is_active': 'فعال', 'image': 'عکس آموزشی', 'video': 'آپلود ویدیو (MP4 یا WebM)',
                  'prescription_type': 'نوع اجرای حرکت', 'demo_gif': 'آپلود گیف آموزشی کوتاه (GIF)'}
        widgets = {name: forms.CheckboxSelectMultiple for name in ['equipment', 'secondary_muscles', 'restrictions']}

    def save(self, commit=True):
        # Older code has duplicate flags; keep the public editor and existing data compatible.
        self.instance.is_compound = self.cleaned_data.get('compound', False)
        self.instance.is_unilateral = self.cleaned_data.get('unilateral', False)
        return super().save(commit=commit)

    def clean_demo_gif(self):
        gif = self.cleaned_data.get('demo_gif')
        if gif and hasattr(gif, 'content_type'):
            from PIL import Image
            if gif.size > 8 * 1024 * 1024:
                raise forms.ValidationError('حجم گیف باید کمتر از ۸ مگابایت باشد.')
            try:
                gif.seek(0)
                with Image.open(gif) as animation:
                    if animation.format != 'GIF' or getattr(animation, 'n_frames', 1) < 2:
                        raise forms.ValidationError('فایل باید گیف متحرک باشد، نه عکس ثابت.')
            finally:
                gif.seek(0)
        return gif

    def clean_video(self):
        video = self.cleaned_data.get('video')
        if video and hasattr(video, 'content_type'):
            if video.name.lower().rsplit('.', 1)[-1] not in ('mp4', 'webm'):
                raise forms.ValidationError('ویدیو باید MP4 یا WebM باشد.')
            if video.size > 100 * 1024 * 1024:
                raise forms.ValidationError('حجم ویدیو باید کمتر از ۱۰۰ مگابایت باشد.')
        return video


class EngineSettingsForm(forms.ModelForm):
    class Meta:
        model = WorkoutEngineSettings
        fields = ['model_enabled', 'ranking_enabled', 'dose_enabled']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        policy = self.instance.policy or default_policy()
        names = {'rep_min': 'حداقل تکرار', 'rep_max': 'حداکثر تکرار', 'sets_beginner': 'ست پایه مبتدی',
                 'sets_intermediate': 'ست پایه متوسط', 'sets_advanced': 'ست پایه پیشرفته',
                 'rest_compound': 'استراحت چندمفصلی (ثانیه)', 'rest_isolation': 'استراحت تک‌مفصلی (ثانیه)'}
        self.goal_sections = []
        for goal, label in Assessment.GOAL_CHOICES:
            fields = []
            for key, title in names.items():
                low, high = (4, 30) if key.startswith('rep') else (60, 180) if key.startswith('rest') else (1, {'sets_beginner':3, 'sets_intermediate':4, 'sets_advanced':5}[key])
                name = goal + '__' + key
                self.fields[name] = forms.IntegerField(label=title, min_value=low, max_value=high, initial=policy['goals'][goal][key])
                fields.append(self[name])
            self.goal_sections.append((label, fields))
        titles = {'goal':'تناسب با هدف', 'level':'تناسب با سطح', 'focus':'عضله جلسه', 'priority':'ناحیه اولویت‌دار',
                  'pattern':'الگوی حرکت', 'compound':'حرکات چندمفصلی'}
        self.ranking_fields = []
        for key, title in titles.items():
            name = 'rank__' + key
            self.fields[name] = forms.IntegerField(label=title, min_value=0, max_value=100, initial=policy['ranking'][key])
            self.ranking_fields.append(self[name])

    def clean(self):
        data = super().clean()
        for goal, _ in Assessment.GOAL_CHOICES:
            low, high = data.get(goal + '__rep_min'), data.get(goal + '__rep_max')
            if low is not None and high is not None and low > high:
                self.add_error(goal + '__rep_max', 'حداکثر تکرار نباید کمتر از حداقل باشد.')
        return data

    def save(self, commit=True):
        policy = default_policy()
        for goal, values in policy['goals'].items():
            for key in values:
                values[key] = self.cleaned_data[goal + '__' + key]
        for key in policy['ranking']:
            policy['ranking'][key] = self.cleaned_data['rank__' + key]
        self.instance.policy = policy
        self.instance.pk = 1
        return super().save(commit=commit)
