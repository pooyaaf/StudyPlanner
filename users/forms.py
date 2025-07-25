from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, StudyPlan
import json

class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(label='ایمیل')
    phone = forms.CharField(label='شماره تلفن', max_length=20)
    address = forms.CharField(label='آدرس', max_length=255)
    city = forms.CharField(label='شهر', max_length=100)
    educational_level = forms.ChoiceField(
        label='پایه تحصیلی',
        choices=User.EDUCATIONAL_LEVELS
    )
    field_study = forms.ChoiceField(
        label='رشته تحصیلی',
        choices=User.FIELD_STUDY_CHOICES,
        required=True
    )
    test_institute = forms.CharField(label='آزمونگاه', max_length=100)
    available_time = forms.IntegerField(
        label='زمان مطالعه روزانه (ساعت)',
        min_value=1,
        max_value=24
    )
    

    class Meta:
        model = User
        fields = [
            'username', 'email', 'password1', 'password2',
            'phone', 'address', 'city', 'educational_level',
            'field_study', 'test_institute', 'available_time'
        ]

class UserUpdateForm(forms.ModelForm):
    email = forms.EmailField(label='ایمیل')
    phone = forms.CharField(label='شماره تلفن', max_length=20)
    address = forms.CharField(label='آدرس', max_length=255)
    city = forms.CharField(label='شهر', max_length=100)
    educational_level = forms.ChoiceField(
        label='پایه تحصیلی',
        choices=User.EDUCATIONAL_LEVELS
    )
    field_study = forms.ChoiceField(
        label='رشته تحصیلی',
        choices=User.FIELD_STUDY_CHOICES,
        required=True
    )
    test_institute = forms.CharField(label='آزمونگاه', max_length=100)
    study_level = forms.ChoiceField(
        label='سطح تحصیلی',
        choices=User.STUDY_LEVELS
    )
    available_time = forms.IntegerField(
        label='زمان مطالعه روزانه (ساعت)',
        min_value=1,
        max_value=24
    )

    class Meta:
        model = User
        fields = [
            'username', 'email', 'phone', 'address', 'city',
            'educational_level', 'field_study', 'test_institute', 'study_level',
            'available_time', 'is_approved', 'notes'
        ]

class StudyPlanForm(forms.ModelForm):
    plan_data_json = forms.CharField(
        widget=forms.Textarea,
        label='داده های برنامه (JSON)',
        help_text='فرمت JSON برنامه درسی را وارد کنید'
    )
    
    class Meta:
        model = StudyPlan
        fields = ['name', 'educational_level', 'field_study', 'test_institute', 'description']
        labels = {
            'name': 'نام برنامه',
            'educational_level': 'پایه تحصیلی',
            'field_study': 'رشته تحصیلی',
            'test_institute': 'آزمونگاه',
            'description': 'توضیحات'
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.initial['plan_data_json'] = json.dumps(self.instance.plan_data, indent=2, ensure_ascii=False)
    
    def clean_plan_data_json(self):
        data = self.cleaned_data['plan_data_json']
        try:
            return json.loads(data)
        except json.JSONDecodeError:
            raise forms.ValidationError('فرمت JSON نامعتبر است')

class AssignPlanForm(forms.Form):
    study_plan = forms.ModelChoiceField(
        queryset=StudyPlan.objects.none(),
        label='برنامه مطالعه'
    )
    
    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['study_plan'].queryset = StudyPlan.objects.filter(
            educational_level=user.educational_level,
            field_study=user.field_study
        )