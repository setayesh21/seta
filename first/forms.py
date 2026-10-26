
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction

from .models import (
    Profile,
    AthleteProfile,
    ExpertProfile,
    ExpertVerification,
)

User = get_user_model()


# ==================================================
# فرم ثبت‌نام
# ==================================================

class SignupForm(UserCreationForm):

    ROLE_CHOICES = [
        ("athlete", "ورزشکار"),
        ("expert", "متخصص"),
    ]

    first_name = forms.CharField(
        label="نام",
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            "class": "form-input",
            "placeholder": "نام خود را وارد کنید",
            "autocomplete": "given-name",
        }),
    )

    last_name = forms.CharField(
        label="نام خانوادگی",
        max_length=150,
        required=False,
        widget=forms.TextInput(attrs={
            "class": "form-input",
            "placeholder": "نام خانوادگی خود را وارد کنید",
            "autocomplete": "family-name",
        }),
    )

    email = forms.EmailField(
        label="ایمیل",
        required=False,
        widget=forms.EmailInput(attrs={
            "class": "form-input",
            "placeholder": "ایمیل خود را وارد کنید",
            "autocomplete": "email",
        }),
    )

    role = forms.ChoiceField(
        label="نقش شما",
        choices=ROLE_CHOICES,
        required=True,
        widget=forms.RadioSelect,
    )

    password1 = forms.CharField(
        label="رمز عبور",
        strip=False,
        widget=forms.PasswordInput(attrs={
            "class": "form-input",
            "placeholder": "رمز عبور ۴ رقمی",
            "inputmode": "numeric",
            "maxlength": "4",
            "autocomplete": "new-password",
        }),
    )

    password2 = forms.CharField(
        label="تکرار رمز عبور",
        strip=False,
        widget=forms.PasswordInput(attrs={
            "class": "form-input",
            "placeholder": "تکرار رمز عبور",
            "inputmode": "numeric",
            "maxlength": "4",
            "autocomplete": "new-password",
        }),
    )

    class Meta:
        model = User
        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "password1",
            "password2",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["username"].label = "شماره تلفن همراه"
        self.fields["username"].widget.attrs.update({
            "class": "form-input",
            "placeholder": "شماره تلفن همراه خود را وارد کنید",
            "inputmode": "numeric",
            "maxlength": "11",
            "autocomplete": "tel",
        })

        # اعتبارسنجی رمز چهاررقمی در متدهای clean انجام می‌شود.
        self.fields["password1"].validators = []
        self.fields["password2"].validators = []

        for name, field in self.fields.items():
            if name != "role":
                field.widget.attrs.setdefault("class", "form-input")

    def clean_username(self):
        username = self.cleaned_data.get("username", "").strip()

        # پشتیبانی از ارقام فارسی و عربی
        translation = str.maketrans(
            "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
            "01234567890123456789",
        )
        username = username.translate(translation)

        if not username:
            raise forms.ValidationError(
                "شماره تلفن همراه را وارد کنید."
            )

        if not username.isascii() or not username.isdigit():
            raise forms.ValidationError(
                "شماره تلفن باید فقط شامل عدد باشد."
            )

        if len(username) != 11:
            raise forms.ValidationError(
                "شماره تلفن باید دقیقاً ۱۱ رقم باشد."
            )

        if User.objects.filter(username=username).exists():
            raise forms.ValidationError(
                "این شماره تلفن قبلاً ثبت شده است."
            )

        return username

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip()

        if email and User.objects.filter(
            email__iexact=email
        ).exists():
            raise forms.ValidationError(
                "این ایمیل قبلاً ثبت شده است."
            )

        return email

    def clean_password1(self):
        password = self.cleaned_data.get("password1", "")

        if not password.isascii() or not password.isdigit():
            raise forms.ValidationError(
                "رمز عبور باید فقط شامل اعداد انگلیسی باشد."
            )

        if len(password) != 4:
            raise forms.ValidationError(
                "رمز عبور باید دقیقاً ۴ رقم باشد."
            )

        return password

    def clean_password2(self):
        password1 = self.cleaned_data.get("password1", "")
        password2 = self.cleaned_data.get("password2", "")

        if not password2:
            raise forms.ValidationError(
                "تکرار رمز عبور را وارد کنید."
            )

        if not password2.isascii() or not password2.isdigit():
            raise forms.ValidationError(
                "تکرار رمز عبور باید فقط شامل اعداد انگلیسی باشد."
            )

        if len(password2) != 4:
            raise forms.ValidationError(
                "رمز عبور باید دقیقاً ۴ رقم باشد."
            )

        if password1 and password1 != password2:
            raise forms.ValidationError(
                "رمزهای عبور یکسان نیستند."
            )

        return password2

    def _post_clean(self):
        # اعتبارسنجی مدل حفظ می‌شود، اما اعتبارسنجی قدرت رمز
        # پیش‌فرض UserCreationForm اجرا نمی‌شود.
        super(UserCreationForm, self)._post_clean()

    def save(self, commit=True):
        user = super().save(commit=False)

        user.first_name = self.cleaned_data.get("first_name", "")
        user.last_name = self.cleaned_data.get("last_name", "")
        user.email = self.cleaned_data.get("email", "")

        if commit:
            with transaction.atomic():
                user.save()

                Profile.objects.get_or_create(
                    user=user,
                    defaults={
                        "role": self.cleaned_data["role"],
                    },
                )

        return user


# ==================================================
# فرم پروفایل ورزشکار
# ==================================================

class AthleteProfileForm(forms.ModelForm):

    class Meta:
        model = AthleteProfile

        fields = [
            "height",
            "weight",
            "sport",
            "goal",
            "activity_level",
        ]

        labels = {
            "height": "قد",
            "weight": "وزن",
            "sport": "رشته ورزشی",
            "goal": "هدف",
            "activity_level": "سطح فعالیت",
        }

        widgets = {
            "height": forms.NumberInput(attrs={
                "placeholder": "قد به سانتی‌متر",
                "class": "auth-input",
            }),

            "weight": forms.NumberInput(attrs={
                "placeholder": "وزن به کیلوگرم",
                "class": "auth-input",
            }),

            "sport": forms.TextInput(attrs={
                "placeholder": "مثلاً بدنسازی، دو و میدانی",
                "class": "auth-input",
            }),

            "goal": forms.TextInput(attrs={
                "placeholder": "مثلاً افزایش قدرت یا آمادگی ورزشی",
                "class": "auth-input",
            }),

            "activity_level": forms.Select(
                choices=[
                    ("", "انتخاب کن"),
                    ("beginner", "مبتدی"),
                    ("intermediate", "متوسط"),
                    ("advanced", "پیشرفته"),
                ],
                attrs={
                    "class": "auth-input",
                },
            ),
        }


# ==================================================
# فرم پروفایل متخصص
# ==================================================

class ExpertProfileForm(forms.ModelForm):

    class Meta:
        model = ExpertProfile

        fields = [
            "expert_type",
            "bio",
            "experience_years",
            "profile_image",
            "introduction_video",
        ]

        labels = {
            "expert_type": "نوع تخصص",
            "bio": "درباره شما",
            "experience_years": "سابقه فعالیت",
            "profile_image": "تصویر پروفایل",
            "introduction_video": "ویدئوی معرفی",
        }

        widgets = {
            "expert_type": forms.Select(attrs={
                "class": "profile-input",
            }),

            "bio": forms.Textarea(attrs={
                "class": "profile-input",
                "rows": 5,
                "placeholder": "درباره تخصص و تجربه خود بنویسید...",
            }),

            "experience_years": forms.NumberInput(attrs={
                "class": "profile-input",
                "min": 0,
            }),

            "profile_image": forms.ClearableFileInput(attrs={
                "class": "profile-input",
                "accept": "image/*",
            }),

            "introduction_video": forms.ClearableFileInput(attrs={
                "class": "profile-input",
                "accept": "video/*",
            }),
        }


# ==================================================
# فرم تأیید هویت متخصص
# ==================================================

class ExpertVerificationForm(forms.ModelForm):

    class Meta:
        model = ExpertVerification

        fields = [
            "national_id",
            "certificate",
            "identity_document",
            "additional_document",
        ]

        labels = {
            "national_id": "کد ملی",
            "certificate": "مدرک تخصصی",
            "identity_document": "مدرک شناسایی",
            "additional_document": "مدرک تکمیلی",
        }

        widgets = {
            "national_id": forms.TextInput(attrs={
                "class": "profile-input",
                "placeholder": "کد ملی",
            }),

            "certificate": forms.ClearableFileInput(attrs={
                "class": "profile-input",
            }),

            "identity_document": forms.ClearableFileInput(attrs={
                "class": "profile-input",
            }),

            "additional_document": forms.ClearableFileInput(attrs={
                "class": "profile-input",
            }),
        }


# ==================================================
# فرم ویرایش اطلاعات کاربر
# ==================================================

class ProfileEditForm(forms.ModelForm):

    class Meta:
        model = User

        fields = [
            "first_name",
            "last_name",
            "email",
        ]

        labels = {
            "first_name": "نام",
            "last_name": "نام خانوادگی",
            "email": "ایمیل",
        }

        widgets = {
            "first_name": forms.TextInput(attrs={
                "class": "profile-input",
                "placeholder": "نام",
                "autocomplete": "given-name",
            }),

            "last_name": forms.TextInput(attrs={
                "class": "profile-input",
                "placeholder": "نام خانوادگی",
                "autocomplete": "family-name",
            }),

            "email": forms.EmailInput(attrs={
                "class": "profile-input",
                "placeholder": "ایمیل",
                "autocomplete": "email",
            }),
        }


from django import forms
from .models import WorkoutFeedback


class WorkoutFeedbackForm(forms.ModelForm):
    class Meta:
        model = WorkoutFeedback
        fields = [
            "difficulty",
            "satisfaction",
            "completed_as_planned",
            "comment",
        ]
        labels = {
            "difficulty": "سختی تمرین",
            "satisfaction": "رضایت از تمرین",
            "completed_as_planned": "تمرین را طبق برنامه انجام دادم",
            "comment": "توضیحات (اختیاری)",
        }
        widgets = {
            "difficulty": forms.Select(attrs={"class": "form-control"}),
            "satisfaction": forms.Select(attrs={"class": "form-control"}),
            "completed_as_planned": forms.CheckboxInput(),
            "comment": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3,
                "maxlength": 500,
                "placeholder": "نظرت درباره این تمرین چیست؟",
            }),
        }


        