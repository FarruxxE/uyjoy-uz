from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import Listing
from .translations import get_translations

INPUT_CLASS = 'w-full rounded-xl border border-gray-200 px-4 py-2.5 text-gray-800 dark:text-gray-100 dark:bg-gray-800 dark:border-gray-700 focus:outline-none focus:ring-2 focus:ring-brand-400'
SELECT_CLASS = INPUT_CLASS + ' bg-white dark:bg-gray-800'


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': INPUT_CLASS}))
    last_name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': INPUT_CLASS}))

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'password1', 'password2')
        widgets = {'username': forms.TextInput(attrs={'class': INPUT_CLASS})}

    def __init__(self, *args, lang='uz', **kwargs):
        super().__init__(*args, **kwargs)
        t = get_translations(lang)
        self.fields['username'].label = t['form_username']
        self.fields['first_name'].label = t['form_first_name']
        self.fields['last_name'].label = t['form_last_name']
        self.fields['password1'].label = t['form_password']
        self.fields['password2'].label = t['form_password2']
        self.fields['password1'].widget.attrs.update({'class': INPUT_CLASS})
        self.fields['password2'].widget.attrs.update({'class': INPUT_CLASS})


class LoginForm(AuthenticationForm):
    def __init__(self, *args, lang='uz', **kwargs):
        super().__init__(*args, **kwargs)
        t = get_translations(lang)
        self.fields['username'].label = t['form_username']
        self.fields['password'].label = t['form_password']


class ListingForm(forms.ModelForm):
    class Meta:
        model = Listing
        fields = [
            'deal_type', 'property_type', 'region', 'title', 'description',
            'price', 'currency', 'district', 'address', 'rooms', 'area_sqm',
            'floor', 'total_floors', 'contact_phone',
        ]
        widgets = {
            'deal_type': forms.Select(attrs={'class': SELECT_CLASS}),
            'property_type': forms.Select(attrs={'class': SELECT_CLASS}),
            'region': forms.Select(attrs={'class': SELECT_CLASS}),
            'title': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': "Masalan: Yunusobodda 3 xonali kvartira"}),
            'description': forms.Textarea(attrs={'class': INPUT_CLASS, 'rows': 5, 'placeholder': "Uy haqida batafsil yozing..."}),
            'price': forms.NumberInput(attrs={'class': INPUT_CLASS, 'placeholder': '0'}),
            'currency': forms.Select(attrs={'class': SELECT_CLASS}),
            'district': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': "Masalan: Yunusobod tumani"}),
            'address': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': "Ko'cha, uy raqami"}),
            'rooms': forms.NumberInput(attrs={'class': INPUT_CLASS, 'min': 0}),
            'area_sqm': forms.NumberInput(attrs={'class': INPUT_CLASS, 'placeholder': 'm²'}),
            'floor': forms.NumberInput(attrs={'class': INPUT_CLASS}),
            'total_floors': forms.NumberInput(attrs={'class': INPUT_CLASS}),
            'contact_phone': forms.TextInput(attrs={'class': INPUT_CLASS, 'placeholder': '+998 90 123 45 67'}),
        }
