from django.urls import path
from .views import *

app_name = "customers"

urlpatterns = [
    path("list/", CustomerListView.as_view(), name="customer-list"),
    path("add/", CustomerCreateView.as_view(), name="customer-add"),
    path("<uuid:pk>/update/", CustomerUpdateView.as_view(), name="customer-update"),
    path("<uuid:pk>/delete/", CustomerDeleteView.as_view(), name="customer-delete"),
]
