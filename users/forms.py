from django.contrib.admin.forms import AdminAuthenticationForm
from django import forms
from django.contrib.auth import authenticate
from django.db.models import Q
from users.models import User


class CustomAdminAuthenticationForm(AdminAuthenticationForm):
    username = forms.CharField(required=True, label='ID/Email/Mobile phone number')

    def clean(self):
        # email = cleaned_data.get('username')
        username = self.data.get('username')
        password = self.data.get('password')
        # mallid = cleaned_data.get('mallid')
        try:
            user = User.objects.get(Q(email__iexact=username) | Q(mallid__iexact=username))

            if not user.check_password(password):
                raise self.get_invalid_login_error()
        except User.DoesNotExist:
            raise self.get_invalid_login_error()

        if username is not None and password:
            self.user_cache = authenticate(
                self.request, username=user.email, password=password
            )
            if self.user_cache is None:
                raise self.get_invalid_login_error()
            else:
                self.confirm_login_allowed(self.user_cache)

        return self.cleaned_data


class CustomUserCreationForm(forms.ModelForm):
    mallid = forms.CharField(label="ID")
    email = forms.EmailField(
        label='Email', max_length=254,
        error_messages={
            'invalid': 'Enter a valid email address.'
        }
    )
    password = forms.CharField(widget=forms.PasswordInput, label="Password")
    confirm_password = forms.CharField(widget=forms.PasswordInput, label="Confirm Password")

    class Meta:
        model = User
        fields = ['mallid', 'email', 'password']

    def clean_email(self):
        email = self.cleaned_data['email']
        mallid = self.cleaned_data.get('mallid')

        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('User with this email already exists.')

        if User.objects.filter(Q(email=mallid) | Q(mallid=email)).exists():
            raise forms.ValidationError('Invalid user registration information.')

        return email

    def clean_mallid(self):
        mallid = self.cleaned_data['mallid']
        if User.objects.filter(mallid=mallid).exists():
            raise forms.ValidationError('User with this ID already exists.')
        return mallid

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password != confirm_password:
            raise forms.ValidationError({'confirm_password': 'Passwords do not match.'})

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.mallid = self.cleaned_data['mallid']
        user.is_staff = 1
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user