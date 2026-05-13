from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.forms import PasswordChangeForm

from team_finder.forms_mixins import GithubUrlValidationMixin

from .models import User
from .utils import validate_phone


class RegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, label="Пароль")

    class Meta:
        model = User
        fields = ["name", "surname", "email", "password"]

    def save(self, commit=True):
        user = User.objects.create_user(
            email=self.cleaned_data["email"],
            name=self.cleaned_data["name"],
            surname=self.cleaned_data["surname"],
            password=self.cleaned_data["password"],
        )

        return user

class LoginForm(forms.Form):
    email = forms.EmailField(label="Email")
    password = forms.CharField(widget=forms.PasswordInput, label="Пароль")

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get("email")
        password = cleaned_data.get("password")

        if email and password:
            user = authenticate(username=email, password=password)

            if user is None:
                raise forms.ValidationError("Неверный имейл или пароль")

            cleaned_data["user"] = user

        return cleaned_data


class EditProfileForm(GithubUrlValidationMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = [
            "name",
            "surname",
            "avatar",
            "about",
            "phone",
            "github_url",
        ]

    def clean_phone(self):
        phone = self.cleaned_data.get("phone")
        return validate_phone(phone, self.instance)


class PasswordChangeUserForm(PasswordChangeForm):
    pass