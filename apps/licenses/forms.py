from django import forms
from .models import License
from django.contrib.auth import get_user_model

User = get_user_model()

class LicenseForm(forms.ModelForm):
    # Add OEM field based on user role
    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)
        
        user = self.request.user if self.request else None
        
        if user and user.is_authenticated:
            if user.role == 'OEM':
                # OEM can only assign to themselves
                self.fields['oem'] = forms.ModelChoiceField(
                    queryset=User.objects.filter(id=user.id),
                    initial=user,
                    widget=forms.Select(attrs={'class': 'form-control'}),
                    required=True,
                    label="OEM (You)"
                )
                # Disable the field for OEM users
                self.fields['oem'].widget.attrs['disabled'] = True
            elif user.role == 'DISTRIBUTOR':
                # Distributor can select from available OEMs
                oems = User.objects.filter(role='OEM', is_active=True, is_deleted=False)
                self.fields['oem'] = forms.ModelChoiceField(
                    queryset=oems,
                    empty_label="Select OEM",
                    widget=forms.Select(attrs={'class': 'form-control'}),
                    required=True,
                    label="Select OEM"
                )
    
    class Meta:
        model = License
        fields = [
            "license_name",
            "description",
            "validity_days",
            "purchase_price",
            "selling_price",
            "is_active",
        ]

        widgets = {
            "license_name": forms.TextInput(attrs={
                "class": "form-control", 
                "placeholder": "Eg: 5×9 Network License",
                "required": "required"
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control", 
                "rows": 2, 
                "placeholder": "Short license description (Optional)"
            }),
            "validity_days": forms.NumberInput(attrs={
                "class": "form-control", 
                "placeholder": "Enter validity in days", 
                "min": "1",
                "required": "required"
            }),
            "purchase_price": forms.NumberInput(attrs={
                "class": "form-control", 
                "placeholder": "₹ Purchase", 
                "min": "0", 
                "step": "0.01",
                "required": "required"
            }),
            "selling_price": forms.NumberInput(attrs={
                "class": "form-control", 
                "placeholder": "₹ Selling", 
                "min": "0", 
                "step": "0.01",
                "required": "required"
            }),
            "is_active": forms.Select(
                choices=[(True, "Active"), (False, "Inactive")],
                attrs={"class": "form-control", "required": "required"},
            ),
        }
    
    def clean_license_name(self):
        license_name = self.cleaned_data.get('license_name')
        if not license_name or len(license_name.strip()) == 0:
            raise forms.ValidationError("License name is required")
        if len(license_name) > 100:
            raise forms.ValidationError("License name cannot exceed 100 characters")
        return license_name.strip()
    
    def clean_description(self):
        description = self.cleaned_data.get('description')
        if description and len(description) > 500:
            raise forms.ValidationError("Description cannot exceed 500 characters")
        return description
    
    def clean_validity_days(self):
        validity_days = self.cleaned_data.get('validity_days')
        if not validity_days:
            raise forms.ValidationError("Validity days is required")
        if validity_days < 1:
            raise forms.ValidationError("Validity must be at least 1 day")
        if validity_days > 3650:  # 10 years
            raise forms.ValidationError("Validity cannot exceed 10 years (3650 days)")
        return validity_days
    
    def clean_purchase_price(self):
        purchase_price = self.cleaned_data.get('purchase_price')
        if purchase_price is None:
            raise forms.ValidationError("Purchase price is required")
        if purchase_price < 0:
            raise forms.ValidationError("Purchase price cannot be negative")
        if purchase_price > 1000000000:  # 1 billion
            raise forms.ValidationError("Purchase price is too high")
        return round(purchase_price, 2)
    
    def clean_selling_price(self):
        selling_price = self.cleaned_data.get('selling_price')
        if selling_price is None:
            raise forms.ValidationError("Selling price is required")
        if selling_price < 0:
            raise forms.ValidationError("Selling price cannot be negative")
        if selling_price > 1000000000:  # 1 billion
            raise forms.ValidationError("Selling price is too high")
        return round(selling_price, 2)
    
    def clean_oem(self):
        """Special handling for OEM field when disabled"""
        user = self.request.user if hasattr(self, 'request') else None
        oem = self.cleaned_data.get('oem')
        
        # If field is disabled (for OEM users), get the user as OEM
        if user and user.role == 'OEM' and not oem:
            return user
        
        return oem
    
    def clean(self):
        cleaned_data = super().clean()
        purchase = cleaned_data.get("purchase_price")
        selling = cleaned_data.get("selling_price")
        oem = cleaned_data.get("oem")
        license_name = cleaned_data.get('license_name')
        
        # Validate prices
        if purchase and selling and selling < purchase:
            self.add_error('selling_price', 
                "Selling price must be greater than or equal to purchase price")
        
        # Check for duplicate license name
        if license_name and oem:
            # Check if license with same name exists for this OEM
            if self.instance.pk:
                # For updates, exclude current instance
                existing = License.objects.filter(
                    oem=oem, 
                    license_name__iexact=license_name
                ).exclude(pk=self.instance.pk).exists()
            else:
                # For new licenses
                existing = License.objects.filter(
                    oem=oem, 
                    license_name__iexact=license_name
                ).exists()
            
            if existing:
                self.add_error('license_name', 
                    f"License '{license_name}' already exists for this OEM")
        
        return cleaned_data