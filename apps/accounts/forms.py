from django import forms
from django.contrib.auth import get_user_model
from django.db import transaction
from .models import OEMProfile, PartnerProfile
from django.core.exceptions import ValidationError
 

User = get_user_model()

class LoginForm(forms.Form):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Username"
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Password"
        })
    )





    
class OEMCreateForm(forms.Form):
    # ---- User fields ----
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={"class": "form-control"})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"class": "form-control"})
    )
    first_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={"class": "form-control"})
    )
    last_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={"class": "form-control"})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control"})
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control"})
    )

    # ---- OEM fields ----
    brand_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={"class": "form-control"})
    )
    company_name = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={"class": "form-control"})
    )
    address = forms.CharField(
        widget=forms.Textarea(attrs={
            "class": "form-control",
            "rows": 3
        })
    )
    country_of_origin = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={"class": "form-control"})
    )
    is_verified = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"})
    )

    # ---- Validation ----
    def clean_username(self):
        username = self.cleaned_data["username"]
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Username already exists")
        return username

    def clean_email(self):
        email = self.cleaned_data["email"]
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Email already exists")
        return email

    # ---- Save ----
    @transaction.atomic
    def save(self, created_by=None):
        """
        Creates User + OEMProfile atomically
        """
        user = User.objects.create_user(
            username=self.cleaned_data["username"],
            email=self.cleaned_data["email"],
            password=self.cleaned_data["password"],
            first_name=self.cleaned_data["first_name"],
            last_name=self.cleaned_data["last_name"],
            role="OEM",
            parent=created_by,
            is_active=True,
        )

        oem = OEMProfile.objects.create(
            user=user,
            brand_name=self.cleaned_data["brand_name"],
            company_name=self.cleaned_data["company_name"],
            address=self.cleaned_data["address"],
            country_of_origin=self.cleaned_data["country_of_origin"],
            is_verified=self.cleaned_data.get("is_verified", False),
            created_by=created_by,
        )

        return oem



class OEMUpdateForm(forms.ModelForm):
    # -------- USER FIELDS --------
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={"class": "form-control"})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"class": "form-control"})
    )
    first_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={"class": "form-control"})
    )
    last_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={"class": "form-control"})
    )

    password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
        help_text="Leave blank if you don't want to change password"
    )
    confirm_password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs={"class": "form-control"})
    )

    # -------- OEM PROFILE --------
    class Meta:
        model = OEMProfile
        fields = [
            "username",
            "email",
            "first_name",
            "last_name",
            "brand_name",
            "company_name",
            "address",
            "country_of_origin",
            "is_verified",
        ]
        widgets = {
            "brand_name": forms.TextInput(attrs={"class": "form-control"}),
            "company_name": forms.TextInput(attrs={"class": "form-control"}),
            "address": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "country_of_origin": forms.TextInput(attrs={"class": "form-control"}),
            "is_verified": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    # -------- INITIAL DATA --------
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            user = self.instance.user
            self.fields["username"].initial = user.username
            self.fields["email"].initial = user.email
            self.fields["first_name"].initial = user.first_name
            self.fields["last_name"].initial = user.last_name

    # -------- VALIDATION --------
    def clean_username(self):
        username = self.cleaned_data["username"]
        qs = User.objects.filter(username=username).exclude(pk=self.instance.user.pk)
        if qs.exists():
            raise forms.ValidationError("Username already exists")
        return username

    def clean_email(self):
        email = self.cleaned_data["email"]
        qs = User.objects.filter(email=email).exclude(pk=self.instance.user.pk)
        if qs.exists():
            raise forms.ValidationError("Email already exists")
        return email

    def clean(self):
        cleaned_data = super().clean()
        pwd = cleaned_data.get("password")
        cpwd = cleaned_data.get("confirm_password")

        if pwd or cpwd:
            if pwd != cpwd:
                raise forms.ValidationError("Passwords do not match")
        return cleaned_data

    # -------- SAVE BOTH MODELS --------
    def save(self, commit=True):
        oem = super().save(commit=False)
        user = oem.user

        user.username = self.cleaned_data["username"]
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]

        if self.cleaned_data.get("password"):
            user.set_password(self.cleaned_data["password"])

        if commit:
            user.save()
            oem.save()

        return oem

    

    


class PartnerCreateForm(forms.Form):
    # ---------- USER FIELDS ----------
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={"class": "form-control"})
    )

    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"class": "form-control"})
    )

    first_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={"class": "form-control"})
    )

    last_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={"class": "form-control"})
    )

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control"})
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control"})
    )

    # ---------- PARTNER FIELDS ----------
    company_name = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={"class": "form-control"})
    )

    registered_address = forms.CharField(
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 3})
    )

    contact_number = forms.CharField(
        max_length=15,
        widget=forms.TextInput(attrs={"class": "form-control"})
    )

    gst_number = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={"class": "form-control"})
    )

    pan_number = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={"class": "form-control"})
    )

    is_verified = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"})
    )

    terms_approved = forms.BooleanField(
        required=True,
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"})
    )

    # ---------- FIELD VALIDATIONS ----------
    def clean_username(self):
        if User.objects.filter(username=self.cleaned_data["username"]).exists():
            raise ValidationError("Username already exists.")
        return self.cleaned_data["username"]

    def clean_email(self):
        if User.objects.filter(email=self.cleaned_data["email"]).exists():
            raise ValidationError("Email already exists.")
        return self.cleaned_data["email"]

    def clean_gst_number(self):
        gst = self.cleaned_data["gst_number"]
        if PartnerProfile.objects.filter(gst_number=gst).exists():
            raise ValidationError("GST number already registered.")
        return gst

    def clean_pan_number(self):
        pan = self.cleaned_data["pan_number"]
        if PartnerProfile.objects.filter(pan_number=pan).exists():
            raise ValidationError("PAN number already registered.")
        return pan

    def clean_contact_number(self):
        number = self.cleaned_data["contact_number"]
        if not number.isdigit():
            raise ValidationError("Contact number must contain only digits.")
        if len(number) < 10:
            raise ValidationError("Contact number must be at least 10 digits.")
        return number

    # ---------- CROSS-FIELD VALIDATION ----------
    def clean(self):
        cleaned_data = super().clean()

        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        terms = cleaned_data.get("terms_approved")

        if password and confirm_password and password != confirm_password:
            raise ValidationError("Passwords do not match.")

        if not terms:
            raise ValidationError("You must accept the Terms & Conditions.")

        return cleaned_data

    # ---------- SAVE ----------
    @transaction.atomic
    def save(self, created_by=None):
        user = User.objects.create_user(
            username=self.cleaned_data["username"],
            email=self.cleaned_data["email"],
            password=self.cleaned_data["password"],
            first_name=self.cleaned_data["first_name"],
            last_name=self.cleaned_data["last_name"],
            role="PARTNER",
            parent=created_by,
            is_active=True,
        )

        partner = PartnerProfile.objects.create(
            user=user,
            company_name=self.cleaned_data["company_name"],
            registered_address=self.cleaned_data["registered_address"],
            contact_number=self.cleaned_data["contact_number"],
            gst_number=self.cleaned_data["gst_number"],
            pan_number=self.cleaned_data["pan_number"],
            is_verified=self.cleaned_data.get("is_verified", False),
            terms_approved=True,
            created_by=created_by,
        )

        return partner





class PartnerUpdateForm(forms.ModelForm):
    # ---- User fields ----
    username = forms.CharField(
        disabled=True,
        widget=forms.TextInput(attrs={"class": "form-control"})
    )
    email = forms.EmailField(
        disabled=True,
        widget=forms.EmailInput(attrs={"class": "form-control"})
    )
    first_name = forms.CharField(
        widget=forms.TextInput(attrs={"class": "form-control"})
    )
    last_name = forms.CharField(
        widget=forms.TextInput(attrs={"class": "form-control"})
    )

    class Meta:
        model = PartnerProfile
        fields = [
            "company_name",
            "registered_address",
            "contact_number",
            "gst_number",
            "pan_number",
            "terms_approved",
            "is_verified",
        ]
        widgets = {
            "company_name": forms.TextInput(attrs={"class": "form-control"}),
            "registered_address": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "contact_number": forms.TextInput(attrs={"class": "form-control"}),
            "gst_number": forms.TextInput(attrs={"class": "form-control", "readonly": True}),
            "pan_number": forms.TextInput(attrs={"class": "form-control", "readonly": True}),
            "terms_approved": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "is_verified": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance and self.instance.pk:
            self.fields["username"].initial = self.instance.user.username
            self.fields["email"].initial = self.instance.user.email
            self.fields["first_name"].initial = self.instance.user.first_name
            self.fields["last_name"].initial = self.instance.user.last_name

    def save(self, commit=True):
        partner = super().save(commit=False)

        user = partner.user
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]

        if commit:
            user.save()
            partner.save()

        return partner
