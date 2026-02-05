from django.urls import path
from .views import *

app_name = "orders"

urlpatterns = [
    path("list/", OrderListView.as_view(), name="order-list"),
    path("add/", OrderCreateView.as_view(), name="order-add"),
    path("<uuid:pk>/", OrderDetailView.as_view(), name="order-detail"),
    path("<uuid:pk>/delete/", OrderDeleteView.as_view(), name="order-delete"),
    path("<uuid:pk>/confirm/", OrderConfirmView.as_view(), name="order-confirm"),
    path("<uuid:pk>/cancel/", OrderCancelView.as_view(), name="order-cancel"),
    path("ajax/licenses/", ajax_load_oem_licenses, name="ajax-load-licenses"),

]
