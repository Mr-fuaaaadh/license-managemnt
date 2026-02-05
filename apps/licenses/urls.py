from django.urls import path
from .views import (
    LicenseListView,
    LicenseCreateView,
    LicenseUpdateView,
    LicenseDeleteView,
)

app_name = "licenses"

urlpatterns = [
    path("add/", LicenseCreateView.as_view(), name="licenses-add"),
    path("list/", LicenseListView.as_view(), name="licenses-list"),
    path("<uuid:pk>/update/", LicenseUpdateView.as_view(), name="licenses-update"),
    path("<uuid:pk>/delete/", LicenseDeleteView.as_view(), name="licenses-delete"),
]
