import uuid
from django.db import models
from django.conf import settings
from apps.licenses.models import License


class Order(models.Model):
    STATUS_CHOICES = (
        ("DRAFT", "Draft"),
        ("PENDING","Pending"),
        ("CONFIRMED", "Confirmed"),
        ("PAID", "Paid"),
        ("CANCELLED", "Cancelled"),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order_id = models.CharField(max_length=30, unique=True)

    distributor = models.ForeignKey( settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name="orders_created",limit_choices_to={"role": "DISTRIBUTOR"})
    customer = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name="orders",limit_choices_to={"role": "CUSTOMER"} )
    oem = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name="oem_orders",limit_choices_to={"role": "OEM"})
    shipping_name = models.CharField(max_length=200)
    shipping_address = models.TextField()
    shipping_country = models.CharField(max_length=100)
    shipping_phone = models.CharField(max_length=20)
    license_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    grand_total = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING")

    created_at = models.DateTimeField(auto_now_add=True)

    def calculate_totals(self):
        total = sum(item.subtotal for item in self.items.all())
        self.license_amount = total
        self.grand_total = total + self.tax_amount
        self.save(update_fields=["license_amount", "grand_total"])

    def __str__(self):
        return self.order_id



class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        related_name="items",
        on_delete=models.CASCADE
    )

    license = models.ForeignKey(
        License,
        on_delete=models.PROTECT
    )

    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, editable=False)

    def save(self, *args, **kwargs):
        if self.unit_price is None:
            self.unit_price = self.license.selling_price

        self.subtotal = self.unit_price * self.quantity
        super().save(*args, **kwargs)

        # 🔥 AUTO UPDATE ORDER TOTAL
        self.order.calculate_totals()

    def delete(self, *args, **kwargs):
        order = self.order
        super().delete(*args, **kwargs)
        order.calculate_totals()

    def __str__(self):
        return f"{self.license.license_name} × {self.quantity}"

