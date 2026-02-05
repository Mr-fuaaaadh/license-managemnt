from django import forms
from django_ckeditor_5.widgets import CKEditor5Widget
from .models import Feed

class FeedForm(forms.ModelForm):
    class Meta:
        model = Feed
        fields = ['title', 'content', 'image', 'is_active']
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make CKEditor widget with proper configuration
        self.fields['content'].widget = CKEditor5Widget(
            attrs={"class": "django-ckeditor5-widget"},
            config_name="default"
        )