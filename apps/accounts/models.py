import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    ROLE_CHOICES = (
        ('DISTRIBUTOR', 'Distributor'),
        ('OEM', 'OEM'),
        ('PARTNER', 'Partner'),
        ('CUSTOMER', 'Customer'),
    )

    email = models.EmailField(unique=True, db_index=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, db_index=True)

    parent = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        related_name='children',
        on_delete=models.CASCADE,
        db_index=True
    )

    is_active = models.BooleanField(default=True)
    is_deleted = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    REQUIRED_FIELDS = ['email', 'role']

    class Meta:
        indexes = [
            models.Index(fields=['role']),
            models.Index(fields=['parent']),
            models.Index(fields=['is_active']),
            models.Index(fields=['is_deleted']),
        ]

    def soft_delete(self):
        self.is_deleted = True
        self.is_active = False
        self.save(update_fields=['is_deleted', 'is_active'])

    def __str__(self):
        return f"{self.username} ({self.role})"




class OEMProfile(models.Model):
    user = models.OneToOneField(User,on_delete=models.CASCADE,related_name='oem_profile')
    brand_name = models.CharField(max_length=150, db_index=True)
    company_name = models.CharField(max_length=200, db_index=True)
    address = models.TextField()
    country_of_origin = models.CharField(max_length=100, db_index=True)
    is_verified = models.BooleanField(default=False)
    created_by = models.ForeignKey(User,null=True,blank=True,related_name='created_oems',on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['brand_name']),
            models.Index(fields=['company_name']),
            models.Index(fields=['country_of_origin']),
            models.Index(fields=['is_verified']),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=['user'],
                name='unique_oem_per_user'
            )
        ]

    def __str__(self):
        return f"{self.brand_name} - {self.company_name}"





class PartnerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='partner_profile')

    company_name = models.CharField(max_length=200, db_index=True)
    registered_address = models.TextField()
    email = models.EmailField(db_index=True)
    contact_number = models.CharField(max_length=20)

    gst_number = models.CharField(max_length=20, unique=True)
    pan_number = models.CharField(max_length=20, unique=True)

    terms_approved = models.BooleanField(default=False)
    registration_email_sent = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)

    created_by = models.ForeignKey(User, null=True, blank=True,related_name='created_partners',on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return f"Partner Profile: {self.company_name} ({self.user.username})"
    


class CustomerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='customer_profile')
    company_name = models.CharField(max_length=200, db_index=True)
    address = models.TextField()
    country = models.CharField(max_length=100, db_index=True)
    email = models.EmailField(db_index=True)
    contact_number = models.CharField(max_length=20)
    created_by = models.ForeignKey(User, null=True, blank=True,related_name='created_customers',on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Customer Profile: {self.company_name} ({self.user.username})"
