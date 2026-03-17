from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import Application
import re
from django.utils import timezone

class UserRegistrationForm(UserCreationForm):
    # Поля для ФИО и телефона
    full_name = forms.CharField(
        max_length=150,
        label='ФИО',
        widget=forms.TextInput(attrs={
            'class': 'form-control', 
            'placeholder': 'Иванов Иван Иванович'
        })
    )
    phone = forms.CharField(
        max_length=17,
        label='Телефон',
        widget=forms.TextInput(attrs={
            'class': 'form-control', 
            'placeholder': '8(999)123-45-67'
        })
    )
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={
            'class': 'form-control', 
            'placeholder': 'user@example.com'
        })
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'ivanov123'
            }),
        }

    # Валидация логина
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if len(username) < 6:
            raise forms.ValidationError('Логин должен быть не менее 6 символов.')
        if not re.match(r'^[a-zA-Z0-9]+$', username):
            raise forms.ValidationError('Только латиница и цифры.')
        return username

    # Валидация пароля
    def clean_password1(self):
        password = self.cleaned_data.get('password1')
        if len(password) < 8:
            raise forms.ValidationError('Пароль должен быть не менее 8 символов.')
        return password

    # Валидация ФИО
    def clean_full_name(self):
        full_name = self.cleaned_data.get('full_name')
        # Разрешаем кириллицу, пробелы и дефисы
        if not re.match(r'^[а-яА-ЯёЁ\s\-]+$', full_name):
            raise forms.ValidationError('ФИО должно содержать только буквы кириллицы, пробелы и дефисы.')
        # Проверяем что есть хотя бы два слова (фамилия и имя)
        parts = full_name.split()
        if len(parts) < 2:
            raise forms.ValidationError('Введите фамилию и имя.')
        return full_name

    # Валидация телефона
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        # Формат: 8(999)123-45-67
        pattern = r'^8\(\d{3}\)\d{3}-\d{2}-\d{2}$'
        if not re.match(pattern, phone):
            raise forms.ValidationError('Формат: 8(XXX)XXX-XX-XX')
        return phone

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        
        # Разбиваем ФИО на first_name и last_name
        full_name = self.cleaned_data['full_name'].split()
        if len(full_name) >= 2:
            user.last_name = full_name[0]  # Фамилия
            user.first_name = ' '.join(full_name[1:])  # Имя и отчество
        else:
            user.first_name = full_name[0]
        
        if commit:
            user.save()
            # Сохраняем телефон в профиль (нужно создать модель Profile)
            # Пока просто сохраняем в user, но лучше создать Profile
        return user

class UserLoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control', 
            'placeholder': 'Логин'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control', 
            'placeholder': 'Пароль'
        })
    )

class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['course', 'desired_start_date', 'payment_method']
        widgets = {
            'course': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Например: Python для начинающих'
            }),
            'desired_start_date': forms.DateInput(
                attrs={
                    'type': 'date',
                    'class': 'form-control',
                    'min': timezone.now().date().isoformat()  # Запрет прошлых дат
                }
            ),
            'payment_method': forms.Select(attrs={
                'class': 'form-control'
            }),
        }
        labels = {
            'course': 'Название курса',
            'desired_start_date': 'Желаемая дата начала',
            'payment_method': 'Способ оплаты',
        }

    def clean_desired_start_date(self):
        date = self.cleaned_data.get('desired_start_date')
        if date and date < timezone.now().date():
            raise forms.ValidationError('Дата начала не может быть в прошлом.')
        return date

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['review_text', 'review_rating']
        widgets = {
            'review_text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Напишите ваш отзыв о курсе...'
            }),
            'review_rating': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1,
                'max': 5,
                'placeholder': 'Оценка от 1 до 5'
            }),
        }
        labels = {
            'review_text': 'Текст отзыва',
            'review_rating': 'Оценка',
        }

    def clean_review_rating(self):
        rating = self.cleaned_data.get('review_rating')
        if rating and (rating < 1 or rating > 5):
            raise forms.ValidationError('Оценка должна быть от 1 до 5.')
        return rating