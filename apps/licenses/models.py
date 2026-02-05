import uuid
from django.db import models
from django.conf import settings


class License(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    oem = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="licenses",
        limit_choices_to={"role": "OEM"}
    )

    license_name = models.CharField(max_length=150)
    description = models.TextField(blank=True)

    validity_days = models.PositiveIntegerField(
        help_text="License validity in days (e.g., 30, 90, 365)"
    )

    purchase_price = models.DecimalField(max_digits=10, decimal_places=2)
    selling_price = models.DecimalField(max_digits=10, decimal_places=2)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        unique_together = ("oem", "license_name")

    def __str__(self):
        return self.license_name
