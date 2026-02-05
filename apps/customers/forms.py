from django import forms
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password
from apps.accounts.models import User, CustomerProfile
import re


class CustomerForm(forms.ModelForm):
    username = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={"class": "form-control"})
    )

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={"class": "form-control"})
    )

    password = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={"class": "form-control"})
    )

    class Meta:
        model = CustomerProfile
        fields = [
            "company_name",
            "address",
            "country",
            "contact_number",
        ]
        widgets = {
            "company_name": forms.TextInput(attrs={"class": "form-control"}),
            "address": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "country": forms.TextInput(attrs={"class": "form-control"}),
            "contact_number": forms.TextInput(attrs={"class": "form-control"}),
        }

    # 🔐 FIELD VALIDATIONS

    def clean_username(self):
        username = self.cleaned_data["username"]
        if User.objects.filter(username=username).exists():
            raise ValidationError("Username already exists")
        return username

    def clean_email(self):
        email = self.cleaned_data["email"]
        if User.objects.filter(email=email).exists():
            raise ValidationError("Email already exists")
        return email

    def clean_password(self):
        password = self.cleaned_data["password"]
        validate_password(password)  # Django password rules
        return password

    def clean_contact_number(self):
        number = self.cleaned_data["contact_number"]
        if not re.match(r"^[0-9]{10,15}$", number):
            raise ValidationError("Enter a valid contact number")
        return number

    def clean_country(self):
        country = self.cleaned_data["country"]
        if len(country) < 2:
            raise ValidationError("Country name is too short")
        return country

    # 💾 SAVE LOGIC
    def save(self, commit=True, created_by=None):
        customer_profile = super().save(commit=False)

        user = User.objects.create_user(
            username=self.cleaned_data["username"],
            email=self.cleaned_data["email"],
            password=self.cleaned_data["password"],
            role="CUSTOMER",
            parent=created_by,
        )

        customer_profile.user = user
        customer_profile.email = self.cleaned_data["email"]
        customer_profile.created_by = created_by

        if commit:
            customer_profile.save()

        return customer_profile
