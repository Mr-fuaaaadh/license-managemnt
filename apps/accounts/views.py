from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.views.generic import ListView
from .models import OEMProfile, User, PartnerProfile
from .forms import OEMCreateForm, LoginForm, OEMUpdateForm, PartnerCreateForm , PartnerUpdateForm                                                                                                                                                                                                                 
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render, redirect
from django.views import View
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.contrib.auth import authenticate, login, logout
from .permissions import DistributorRequiredMixin
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect

@method_decorator(csrf_protect, name="dispatch")
class LoginView(View):
    template_name = "accounts/login.html"

    def get(self, request):
        if request.user.is_authenticated:
            return redirect("dashboard:dashboard")
        form = LoginForm()
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        form = LoginForm(request.POST)

        if form.is_valid():
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password"]


            print(f"Attempting login for user: {username}")
            print(f"Password provided: {'*' * len(password)}")  # Do not log actual password

            user = authenticate(request, username=username, password=password)

            if user is not None:
                if user.is_active and not user.is_deleted:
                    login(request, user)
                    return redirect("dashboard:dashboard")
                else:
                    messages.error(request, "Account is inactive or deleted")
            else:
                messages.error(request, "Invalid username or password")

        return render(request, self.template_name, {"form": form})


class LogoutView(View):
    def get(self, request):
        logout(request)
        return redirect("oem:login")


class OEMListView(LoginRequiredMixin, DistributorRequiredMixin, ListView):
    model = OEMProfile
    template_name = "oem/oem_list.html"
    context_object_name = "oems"
    paginate_by = 20
    login_url = "oem:login"

    def get_queryset(self):
        qs = OEMProfile.objects.select_related("user").filter(
            user__role="OEM",
            user__is_deleted=False
        )

        q = self.request.GET.get("q")
        country = self.request.GET.get("country")
        verified = self.request.GET.get("verified")
        sort = self.request.GET.get("sort")

        if q:
            qs = qs.filter(
                Q(user__username__icontains=q) |
                Q(company_name__icontains=q) |
                Q(user__email__icontains=q)
            )

        if country:
            qs = qs.filter(country_of_origin=country)

        if verified in ["0", "1"]:
            qs = qs.filter(is_verified=bool(int(verified)))

        if sort == "name":
            qs = qs.order_by("user__username")
        elif sort == "company":
            qs = qs.order_by("company_name")
        elif sort == "created":
            qs = qs.order_by("-created_at")

        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["countries"] = (
            OEMProfile.objects
            .values_list("country_of_origin", flat=True)
            .distinct()
        )
        return context




class OEMCreateView(LoginRequiredMixin, DistributorRequiredMixin, View):
    template_name = "oem/oem_create.html"
    login_url = "oem:login"

    def get(self, request):
        form = OEMCreateForm()
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        form = OEMCreateForm(request.POST)

        if form.is_valid():
            form.save(created_by=request.user)
            messages.success(request, "OEM created successfully")
            return redirect("oem:oem_list")

        return render(request, self.template_name, {"form": form})

    

class OEMDeleteView(LoginRequiredMixin, DistributorRequiredMixin, View):
    login_url = "oem:login"

    def dispatch(self, request, *args, **kwargs):
        if request.user.role != "DISTRIBUTOR":
            raise PermissionDenied("You are not allowed to delete OEMs")
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, pk):
        try:
            oem = User.objects.get(pk=pk)
            oem.delete()
            messages.success(request, f"OEM '{oem.username}' deleted successfully")

        except OEMProfile.DoesNotExist:
            messages.error(request, "OEM not found")

        return redirect("oem:oem_list")


    

class OEMUpdateView(LoginRequiredMixin, DistributorRequiredMixin, View):
    template_name = "oem/oem_update.html"
    login_url = "oem:login"

    def get_oem(self, pk):
        return get_object_or_404(
            OEMProfile.objects.select_related("user"),
            user__id=pk,
            user__role="OEM",
            user__is_deleted=False
        )

    def get(self, request, pk):
        oem = self.get_oem(pk)
        form = OEMUpdateForm(instance=oem)
        return render(request, self.template_name, {
            "form": form,
            "oem": oem
        })

    def post(self, request, pk):
        oem = self.get_oem(pk)
        form = OEMUpdateForm(request.POST, instance=oem)

        if form.is_valid():
            form.save()
            messages.success(request, "OEM updated successfully")
            return redirect("oem:oem_list")

        return render(request, self.template_name, {
            "form": form,
            "oem": oem
        })

        





class PartnersListView(LoginRequiredMixin, DistributorRequiredMixin, ListView):
    model = PartnerProfile
    template_name = "partners/partners_list.html"
    context_object_name = "partners"
    paginate_by = 20
    login_url = "oem:login"

    def get_queryset(self):
        qs = PartnerProfile.objects.select_related("user").filter(
            user__role="PARTNER",
            user__is_deleted=False
        )

        q = self.request.GET.get("q")
        verified = self.request.GET.get("verified")
        sort = self.request.GET.get("sort")

        if q:
            qs = qs.filter(
                Q(company_name__icontains=q) |
                Q(user__username__icontains=q) |
                Q(user__email__icontains=q) |
                Q(gst_number__icontains=q)
            )

        if verified in ["0", "1"]:
            qs = qs.filter(is_verified=bool(int(verified)))

        if sort == "name":
            qs = qs.order_by("user__username")
        elif sort == "created":
            qs = qs.order_by("-created_at")

        return qs




class PartnerCreateView(LoginRequiredMixin, View):
    template_name = "partners/partner_create.html"
    login_url = "oem:login"

    def dispatch(self, request, *args, **kwargs):
        if request.user.role != "DISTRIBUTOR":
            messages.error(request, "You do not have permission to add partners.")
            return redirect("oem:partner_list")
        return super().dispatch(request, *args, **kwargs)

    def get(self, request):
        return render(request, self.template_name, {"form": PartnerCreateForm()})

    def post(self, request):
        form = PartnerCreateForm(request.POST)

        if form.is_valid():
            form.save(created_by=request.user)
            messages.success(request, "Partner created successfully 🎉")
            return redirect("oem:partner_list")

        messages.error(request, "Please correct the errors below.")
        print(form)
        return render(request, self.template_name, {"form": form})


    



class PartnerUpdateView(LoginRequiredMixin, DistributorRequiredMixin, View):
    template_name = "partners/partner_update.html"
    login_url = "oem:login"

    def get(self, request, pk):
        partner = get_object_or_404(
            PartnerProfile,
            user__id=pk,
            user__role="PARTNER",
            user__is_deleted=False
        )

        form = PartnerUpdateForm(instance=partner)
        return render(request, self.template_name, {"form": form, "partner": partner})

    def post(self, request, pk):
        partner = get_object_or_404(
            PartnerProfile,
            user__id=pk,
            user__role="PARTNER",
            user__is_deleted=False
        )

        form = PartnerUpdateForm(request.POST, instance=partner)

        if form.is_valid():
            form.save()
            messages.success(request, "Partner updated successfully")
            return redirect("partners:partner_list")

        return render(request, self.template_name, {"form": form, "partner": partner})






class PartnerDeleteView(LoginRequiredMixin, DistributorRequiredMixin, View):
    login_url = "oem:login"

    def post(self, request, pk):
        partner = get_object_or_404(
            PartnerProfile,
            user__id=pk,  
            user__role="PARTNER",
            user__is_deleted=False
        )

        partner.user.soft_delete()
        messages.success(request, f"Partner'{partner.user.username}' deleted")

        return redirect("partners:partner_list")
