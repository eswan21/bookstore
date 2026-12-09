from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.db.models import Q


def email_in_use(email, exclude_user=None):
    users = User.objects.filter(Q(email__iexact=email) | Q(username__iexact=email))
    return users.exclude(pk=exclude_user).exists()


class EmailSignupForm(UserCreationForm):
    email = forms.EmailField(max_length=150)

    class Meta(UserCreationForm.Meta):
        fields = ("email",)

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if email_in_use(email):
            raise forms.ValidationError("This email is already registered.")
        self.instance.username = email
        return email
