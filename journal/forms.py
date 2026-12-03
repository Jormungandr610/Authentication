from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Entry


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')


class EntryForm(forms.ModelForm):
    class Meta:
        model = Entry
        fields = ('title', 'body')
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'A few words to remember this by'}),
            'body': forms.Textarea(attrs={'placeholder': 'What is on your mind?', 'rows': 9}),
        }
