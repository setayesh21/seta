from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from .models import Profile, AthleteProfile, ExpertProfile, ExpertVerification


User = get_user_model()


class SignupForm(UserCreationForm):

    ROLE_CHOICES = [
        ('athlete', 'ورزشکار'),
        ('expert', 'متخصص'),
    ]

    first_name = forms.CharField(
        label='نام',
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'نام خود را وارد کنید',
        })
    )

    last_name = forms.CharField(
        label='نام خانوادگی',
        max_length=150,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'نام خانوادگی خود را وارد کنید',
        })
    )

    email = forms.EmailField(
        label='ایمیل',
        required=False,
        widget=forms.EmailInput(attrs={
            'class': 'form-input',
            'placeholder': 'ایمیل خود را وارد کنید',
        })
    )

    role = forms.ChoiceField(
        label='نقش شما',
        choices=ROLE_CHOICES,
        required=True,
        widget=forms.RadioSelect
    )

    password1 = forms.CharField(
        label='رمز عبور',
        required=True,
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'رمز عبور ۴ رقمی خود را وارد کنید',
            'inputmode': 'numeric',
            'maxlength': '4',
        })
    )

    password2 = forms.CharField(
        label='تکرار رمز عبور',
        required=True,
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'رمز عبور را دوباره وارد کنید',
            'inputmode': 'numeric',
            'maxlength': '4',
        })
    )

    class Meta:
        model = User
        fields = (
            'username',
            'first_name',
            'last_name',
            'email',
            'password1',
            'password2',
        )

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['username'].label = 'نام کاربری'

        self.fields['username'].widget.attrs.update({
            'class': 'form-input',
            'placeholder': ' شماره تلفن همراه خود را وارد کنید',
        })

        self.fields['password1'].validators = []
        self.fields['password2'].validators = []

        for name, field in self.fields.items():

            if name != 'role':
                field.widget.attrs['class'] = 'form-input'

    def clean_email(self):

        email = self.cleaned_data.get('email')

        if email and User.objects.filter(email=email).exists():
            raise forms.ValidationError(
                'این ایمیل قبلاً ثبت شده است.'
            )

        return email

    def clean_username(self):

        username = self.cleaned_data.get('username')

        if not username.isdigit():
            raise forms.ValidationError(
                'شماره تلفن باید فقط شامل عدد باشد.'
            )

        if len(username) != 11:
            raise forms.ValidationError(
                'شماره تلفن باید دقیقاً ۱۱ رقم باشد.'
            )

        return username

    def clean_password1(self):

        password = self.cleaned_data.get('password1')

        if not password:
            return password

        if not password.isdigit():
            raise forms.ValidationError(
                'رمز عبور باید فقط شامل اعداد باشد.'
            )

        if len(password) != 4:
            raise forms.ValidationError(
                'رمز عبور باید دقیقاً ۴ رقم باشد.'
            )

        return password

    def clean_password2(self):

        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')

        if password1 and password2:

            if password1 != password2:
                raise forms.ValidationError(
                    'رمزهای عبور یکسان نیستند.'
                )

        return password2

    def save(self, commit=True):

        user = super().save(commit=False)

        user.first_name = self.cleaned_data.get('first_name') or ''
        user.last_name = self.cleaned_data.get('last_name') or ''
        user.email = self.cleaned_data.get('email') or ''

        if commit:

            user.save()

            Profile.objects.create(
                user=user,
                role=self.cleaned_data['role']
            )

        return user


class AthleteProfileForm(forms.ModelForm):

    class Meta:
        model = AthleteProfile
        fields = ['height', 'weight', 'sport', 'goal', 'activity_level']
        widgets = {
            'height': forms.NumberInput(attrs={
                'placeholder': 'قد به سانتی‌متر',
                'class': 'auth-input',
            }),
            'weight': forms.NumberInput(attrs={
                'placeholder': 'وزن به کیلوگرم',
                'class': 'auth-input',
            }),
            'sport': forms.TextInput(attrs={
                'placeholder': 'مثلاً بدنسازی، دو و میدانی',
                'class': 'auth-input',
            }),
            'goal': forms.TextInput(attrs={
                'placeholder': 'مثلاً کاهش وزن، افزایش حجم',
                'class': 'auth-input',
            }),
            'activity_level': forms.Select(
                choices=[
                    ('', 'انتخاب کن'),
                    ('beginner', 'مبتدی'),
                    ('intermediate', 'متوسط'),
                    ('advanced', 'پیشرفته'),
                ],
                attrs={'class': 'auth-input'},
            ),
        }
        labels = {
            'height': 'قد',
            'weight': 'وزن',
            'sport': 'رشته ورزشی',
            'goal': 'هدف',
            'activity_level': 'سطح فعالیت',
        }


class ExpertProfileForm(forms.ModelForm):

    class Meta:
        model = ExpertProfile

        fields = [
            'expert_type',
            'bio',
            'experience_years',
            'profile_image',
            'introduction_video',
        ]

        labels = {
            'expert_type': 'نوع تخصص',
            'bio': 'درباره شما',
            'experience_years': 'سابقه فعالیت',
            'profile_image': 'تصویر پروفایل',
            'introduction_video': 'ویدئوی معرفی',
        }

        widgets = {
            'expert_type': forms.Select(
                attrs={
                    'class': 'profile-input'
                }
            ),

            'bio': forms.Textarea(
                attrs={
                    'class': 'profile-input',
                    'rows': 5,
                    'placeholder': 'درباره تخصص و تجربه خود بنویسید...'
                }
            ),

            'experience_years': forms.NumberInput(
                attrs={
                    'class': 'profile-input',
                    'min': 0
                }
            ),

            'profile_image': forms.ClearableFileInput(
                attrs={
                    'class': 'profile-input',
                    'accept': 'image/*'
                }
            ),

            'introduction_video': forms.ClearableFileInput(
                attrs={
                    'class': 'profile-input',
                    'accept': 'video/*'
                }
            ),
        }

class ExpertVerificationForm(forms.ModelForm):

    class Meta:
        model = ExpertVerification

        fields = [
            'national_id',
            'certificate',
            'identity_document',
            'additional_document',
        ]

        labels = {
            'national_id': 'کد ملی',
            'certificate': 'مدرک تخصصی',
            'identity_document': 'مدرک شناسایی',
            'additional_document': 'مدرک تکمیلی',
        }

        widgets = {
            'national_id': forms.TextInput(
                attrs={
                    'class': 'profile-input',
                    'placeholder': 'کد ملی'
                }
            ),

            'certificate': forms.ClearableFileInput(
                attrs={
                    'class': 'profile-input'
                }
            ),

            'identity_document': forms.ClearableFileInput(
                attrs={
                    'class': 'profile-input'
                }
            ),

            'additional_document': forms.ClearableFileInput(
                attrs={
                    'class': 'profile-input'
                }
            ),
        }        

from django import forms
from django.contrib.auth import get_user_model

User = get_user_model()


class ProfileEditForm(forms.ModelForm):

    class Meta:
        model = User

        fields = [
            'first_name',
            'last_name',
            'email',
        ]

        labels = {
            'first_name': 'نام',
            'last_name': 'نام خانوادگی',
            'email': 'ایمیل',
        }

        widgets = {
            'first_name': forms.TextInput(
                attrs={
                    'class': 'profile-input',
                    'placeholder': 'نام',
                }
            ),

            'last_name': forms.TextInput(
                attrs={
                    'class': 'profile-input',
                    'placeholder': 'نام خانوادگی',
                }
            ),

            'email': forms.EmailInput(
                attrs={
                    'class': 'profile-input',
                    'placeholder': 'ایمیل',
                }
            ),
        }

from .models import ExpertProfile, ExpertVerification
class ExpertVerificationForm(forms.ModelForm):

    class Meta:
        model = ExpertVerification

        fields = [
            'national_id',
            'certificate',
            'identity_document',
            'additional_document',
        ]

        labels = {
            'national_id': 'کد ملی',
            'certificate': 'مدرک تخصصی',
            'identity_document': 'مدرک شناسایی',
            'additional_document': 'مدرک تکمیلی',
        }

        widgets = {
            'national_id': forms.TextInput(
                attrs={
                    'class': 'profile-input',
                    'placeholder': 'کد ملی'
                }
            ),

            'certificate': forms.ClearableFileInput(
                attrs={
                    'class': 'profile-input'
                }
            ),

            'identity_document': forms.ClearableFileInput(
                attrs={
                    'class': 'profile-input'
                }
            ),

            'additional_document': forms.ClearableFileInput(
                attrs={
                    'class': 'profile-input'
                }
            ),
        }

from .models import ExpertVerification


class ExpertVerificationForm(forms.ModelForm):

    class Meta:
        model = ExpertVerification

        fields = [
            'national_id',
            'certificate',
            'identity_document',
            'additional_document',
        ]

        labels = {
            'national_id': 'کد ملی',
            'certificate': 'مدرک تخصصی',
            'identity_document': 'مدرک شناسایی',
            'additional_document': 'مدرک تکمیلی',
        }

        widgets = {
            'national_id': forms.TextInput(
                attrs={
                    'class': 'profile-input',
                    'placeholder': 'کد ملی',
                }
            ),

            'certificate': forms.ClearableFileInput(
                attrs={
                    'class': 'profile-input',
                }
            ),

            'identity_document': forms.ClearableFileInput(
                attrs={
                    'class': 'profile-input',
                }
            ),

            'additional_document': forms.ClearableFileInput(
                attrs={
                    'class': 'profile-input',
                }
            ),
        }

from .models import ExpertVerification


class ExpertVerificationForm(forms.ModelForm):

    class Meta:
        model = ExpertVerification

        fields = [
            'national_id',
            'certificate',
            'identity_document',
            'additional_document',
        ]

        labels = {
            'national_id': 'کد ملی',
            'certificate': 'مدرک تخصصی',
            'identity_document': 'مدرک شناسایی',
            'additional_document': 'مدرک تکمیلی',
        }

        widgets = {
            'national_id': forms.TextInput(
                attrs={
                    'class': 'profile-input',
                    'placeholder': 'کد ملی',
                }
            ),

            'certificate': forms.ClearableFileInput(
                attrs={
                    'class': 'profile-input',
                }
            ),

            'identity_document': forms.ClearableFileInput(
                attrs={
                    'class': 'profile-input',
                }
            ),

            'additional_document': forms.ClearableFileInput(
                attrs={
                    'class': 'profile-input',
                }
            ),
        }                                        