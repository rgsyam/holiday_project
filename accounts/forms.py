from typing import Any
from django import forms
from .models import Profile

from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password

class RegistrationForm(UserCreationForm):
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput, strip=False)
    password2 = forms.CharField(label='Confirm password', widget=forms.PasswordInput, strip=False)
    phone = forms.CharField(label='Phone number')
    email = forms.EmailField(label='Email address')

    class Meta:
        model = User
        fields = ('username', 'email')

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError("Email already in use.")
        return email

    def clean_password2(self):
        p1 = self.cleaned_data.get('password1')
        p2 = self.cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            raise ValidationError("Passwords don't match.")
        validate_password(p1)  # uses Django's password validators
        return p2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])  # hashing handled here
        if commit:
            user.save()
            user.profile.phone = self.cleaned_data['phone']
            user.profile.email = self.cleaned_data['email']
            user.profile.save()
        return user
