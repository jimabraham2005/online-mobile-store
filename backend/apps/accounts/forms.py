import re

from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .models import CustomerProfile
from datetime import date
from django.utils import timezone

USERNAME_PATTERN = re.compile(r'^[A-Za-z0-9_-]{3,20}$')
TEXT_NAME_PATTERN = re.compile(r'^[A-Za-z\s]+$')
POSTAL_CODE_PATTERN = re.compile(r'^(?:\d{5}(?:-\d{4})?|\d{6})$')


class CustomerRegistrationForm(forms.ModelForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Choose a username'})
    )
    first_name = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'})
    )
    last_name = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'name@example.com'})
    )
    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Create password'})
    )
    confirm_password = forms.CharField(
        label="Confirm Password",
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Repeat password'})
    )
    phone = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone number'})
    )
    address = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Street address'})
    )
    city = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City'})
    )
    state = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'State / Province'})
    )
    postal_code = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Postal / Zip code'})
    )
    date_of_birth = forms.DateField(
        label="Date of Birth",
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        })
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field_name in self.fields:
            widget = self.fields[field_name].widget
            css_classes = widget.attrs.get('class', '').split()
            if self.is_bound and field_name in self.errors and 'is-invalid' not in css_classes:
                css_classes.append('is-invalid')
                widget.attrs['aria-invalid'] = 'true'
            widget.attrs['class'] = ' '.join(css_classes)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password']

    def clean_username(self):
        username = (self.cleaned_data.get('username') or '').strip()
        if not username:
            raise ValidationError('Username is required.')
        if len(username) < 3 or len(username) > 20:
            raise ValidationError('Username must be between 3 and 20 characters long.')
        if ' ' in username:
            raise ValidationError('Username cannot contain spaces.')
        if not USERNAME_PATTERN.fullmatch(username):
            raise ValidationError('Username can only contain letters, numbers, underscores, and hyphens.')
        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError('A user with this username already exists.')
        return username

    def clean_email(self):
        email = (self.cleaned_data.get('email') or '').strip()
        if not email:
            raise ValidationError('Email address is required.')
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError('A user with this email address already exists.')
        return email

    def clean_first_name(self):
        first_name = (self.cleaned_data.get('first_name') or '').strip()
        if first_name and not TEXT_NAME_PATTERN.fullmatch(first_name):
            raise ValidationError('First name can only contain letters and spaces.')
        return first_name

    def clean_last_name(self):
        last_name = (self.cleaned_data.get('last_name') or '').strip()
        if last_name and not TEXT_NAME_PATTERN.fullmatch(last_name):
            raise ValidationError('Last name can only contain letters and spaces.')
        return last_name

    def clean_password(self):
        password = self.cleaned_data.get('password')
        if not password:
            raise ValidationError('Password is required.')
        if len(password) < 8:
            raise ValidationError('Password must be at least 8 characters long.')
        if not re.search(r'[A-Z]', password):
            raise ValidationError('Password must contain at least one uppercase letter.')
        if not re.search(r'[a-z]', password):
            raise ValidationError('Password must contain at least one lowercase letter.')
        if not re.search(r'\d', password):
            raise ValidationError('Password must contain at least one number.')
        return password

    def clean_phone(self):
        phone = (self.cleaned_data.get('phone') or '').strip()
        if not phone:
            return ''
        if not re.fullmatch(r'\d{10}', phone):
            raise ValidationError('Phone number must contain exactly 10 digits.')
        return phone

    def clean_address(self):
        address = (self.cleaned_data.get('address') or '').strip()
        if address and len(address) > 255:
            raise ValidationError('Street address is too long. Please keep it under 255 characters.')
        return address

    def clean_city(self):
        city = (self.cleaned_data.get('city') or '').strip()
        if city and not TEXT_NAME_PATTERN.fullmatch(city):
            raise ValidationError('City can only contain letters and spaces.')
        return city

    def clean_state(self):
        state = (self.cleaned_data.get('state') or '').strip()
        if state and not TEXT_NAME_PATTERN.fullmatch(state):
            raise ValidationError('State / Province can only contain letters and spaces.')
        return state

    def clean_postal_code(self):
        postal_code = (self.cleaned_data.get('postal_code') or '').strip()
        if postal_code and not POSTAL_CODE_PATTERN.fullmatch(postal_code):
            raise ValidationError('Enter a valid postal code, such as 12345 or 110001.')
        return postal_code

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', 'Passwords do not match.')
        return cleaned_data
    def clean_date_of_birth(self):
        dob = self.cleaned_data.get('date_of_birth')

        today = timezone.localdate()

        if dob > today:
            raise ValidationError("Date of birth cannot be in the future.")

        age = today.year - dob.year

        if (today.month, today.day) < (dob.month, dob.day):
            age -= 1

        if age < 25 or age > 40:
            raise ValidationError(
                "Registration is allowed only for users aged between 25 and 40 years."
            )

        return dob

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
            profile, _ = CustomerProfile.objects.get_or_create(user=user)
            profile.date_of_birth = self.cleaned_data['date_of_birth']
            profile.phone = self.cleaned_data.get('phone', '')
            profile.address = self.cleaned_data.get('address', '')
            profile.city = self.cleaned_data.get('city', '')
            profile.state = self.cleaned_data.get('state', '')
            profile.postal_code = self.cleaned_data.get('postal_code', '')
            profile.save()
            user.profile = profile
        return user
    


class CustomerProfileForm(forms.ModelForm):
    first_name = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    last_name = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )
    phone = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    address = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    city = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    state = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    postal_code = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = CustomerProfile
        fields = ['phone', 'address', 'city', 'state', 'postal_code']

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['first_name'].initial = user.first_name
            self.fields['last_name'].initial = user.last_name
            self.fields['email'].initial = user.email
            
