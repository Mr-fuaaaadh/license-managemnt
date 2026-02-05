from django.db import models
from django.conf import settings
from django_ckeditor_5.fields import CKEditor5Field

class Feed(models.Model):
    title = models.CharField(max_length=255)
    content = CKEditor5Field('Content', config_name='default')
    image = models.ImageField(upload_to='feeds/', blank=True, null=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-id']

    def __str__(self):
        return self.title
