from django.urls import path
from .views import (
    LoginView,
    LogoutView,

    OEMListView,
    OEMCreateView,
    OEMUpdateView,
    OEMDeleteView,

    PartnersListView,
    PartnerCreateView,
    PartnerUpdateView,
    PartnerDeleteView,
)

app_name = "oem"

urlpatterns = [
    # ================= AUTH =================
    path("login/", LoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),

    # ================= OEM =================
    path("oems/", OEMListView.as_view(), name="oem_list"),
    path("oems/create/", OEMCreateView.as_view(), name="oem_create"),
    path("oems/<uuid:pk>/update/", OEMUpdateView.as_view(), name="oem_update"),
    path("oems/<uuid:pk>/delete/", OEMDeleteView.as_view(), name="oem_delete"),

    # ================= PARTNERS =================
    path("partners/", PartnersListView.as_view(), name="partner_list"),
    path("partners/create/", PartnerCreateView.as_view(), name="partner_create"),
    path("partners/<uuid:pk>/update/", PartnerUpdateView.as_view(), name="partner_update"),
    path("partners/<uuid:pk>/delete/", PartnerDeleteView.as_view(), name="partner_delete"),
]
