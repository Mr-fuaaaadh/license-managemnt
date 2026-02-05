from django.shortcuts import render, redirect
from django.shortcuts import get_object_or_404
from django.views.generic import View, ListView
from django.forms import formset_factory
from django.db import transaction
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.forms import ValidationError
from django.db.models import Q

from .models import License
from .forms import LicenseForm
from apps.accounts.permissions import OEMOrDistributorRequiredMixin


class LicenseCreateView(LoginRequiredMixin, OEMOrDistributorRequiredMixin, View):
    template_name = "licenses/license_add.html"
    login_url = "accounts:login"  # Update with your actual login URL

    def get_formset(self, data=None, files=None):
        """Helper method to create formset with request context"""
        LicenseFormSet = formset_factory(
            LicenseForm, 
            extra=1,
            min_num=1,
            validate_min=True
        )
        
        if data:
            formset = LicenseFormSet(data, files, form_kwargs={'request': self.request})
        else:
            formset = LicenseFormSet(form_kwargs={'request': self.request})
        
        return formset

    def get(self, request):
        formset = self.get_formset()
        return render(request, self.template_name, {
            "formset": formset,
            "user_role": request.user.role
        })

    @transaction.atomic
    def post(self, request):
        formset = self.get_formset(request.POST)
        
        if not formset.is_valid():
            for i, form in enumerate(formset):
                if form.errors:
                    for field, errors in form.errors.items():
                        for error in errors:
                            messages.error(request, f"License {i+1}: {field}: {error}")
            return render(request, self.template_name, {
                "formset": formset,
                "user_role": request.user.role
            })
        
        created_count = 0
        skipped_count = 0
        
        for i, form in enumerate(formset):
            if not form.has_changed() or not form.cleaned_data:
                skipped_count += 1
                continue
            
            try:
                license_obj = form.save(commit=False)
                
                # Get OEM from form (already cleaned)
                oem = form.cleaned_data.get('oem')
                if not oem:
                    messages.error(request, f"License {i+1}: OEM is required")
                    skipped_count += 1
                    continue
                
                # Set the OEM
                license_obj.oem = oem
                license_obj.created_by = request.user
                license_obj.save()
                created_count += 1
                
            except ValidationError as e:
                for error in e:
                    messages.error(request, f"License {i+1}: {error}")
                skipped_count += 1
                continue
            except Exception as e:
                messages.error(request, f"License {i+1}: An unexpected error occurred")
                skipped_count += 1
                continue
        
        # Show success message
        if created_count:
            messages.success(request, f"✅ {created_count} license(s) created successfully")
        
        # Show warning if all were skipped
        if skipped_count == len(formset) and created_count == 0:
            messages.warning(request, "No valid licenses to create")
            return render(request, self.template_name, {
                "formset": self.get_formset(),  # Fresh formset
                "user_role": request.user.role
            })
        
        if created_count > 0:
            return redirect("licenses:licenses-add")  # Redirect to license list
        
        return render(request, self.template_name, {
            "formset": formset,
            "user_role": request.user.role
        })
    



class LicenseListView(LoginRequiredMixin, OEMOrDistributorRequiredMixin, ListView):
    model = License
    template_name = "licenses/license_list.html"
    context_object_name = "licenses"
    paginate_by = 10

    def get_queryset(self):
        user = self.request.user
        qs = License.objects.select_related("oem").all()

        # 🔐 Role-based filtering
        if user.role == "OEM":
            qs = qs.filter(oem=user)

        # 🔍 SEARCH
        search = self.request.GET.get("search")
        if search:
            qs = qs.filter(
                Q(license_name__icontains=search) |
                Q(description__icontains=search)
            )

        status = self.request.GET.get("status")
        if status in ["active", "inactive"]:
            qs = qs.filter(is_active=(status == "active"))

        oem_id = self.request.GET.get("oem")
        if oem_id and user.role != "OEM":
            qs = qs.filter(oem_id=oem_id)

        ordering = self.request.GET.get("sort")
        allowed_sort = [
            "license_name", "-license_name",
            "selling_price", "-selling_price",
            "created_at", "-created_at"
        ]
        if ordering in allowed_sort:
            qs = qs.order_by(ordering)
        else:
            qs = qs.order_by("-created_at")

        return qs



class LicenseUpdateView(LoginRequiredMixin, OEMOrDistributorRequiredMixin, View):
    template_name = "licenses/license_update.html"

    def get_object(self, request, pk):
        qs = License.objects.all()

        if request.user.role == "OEM":
            qs = qs.filter(oem=request.user)

        return get_object_or_404(qs, pk=pk)

    def get(self, request, pk):
        license_obj = self.get_object(request, pk)
        form = LicenseForm(instance=license_obj)
        return render(request, self.template_name, {
            "form": form,
            "license": license_obj
        })

    def post(self, request, pk):
        license_obj = self.get_object(request, pk)
        form = LicenseForm(request.POST, instance=license_obj)

        if form.is_valid():
            form.save()
            messages.success(request, "License updated successfully")
            return redirect("licenses:licenses-list")

        return render(request, self.template_name, {
            "form": form,
            "license": license_obj
        })





class LicenseDeleteView(LoginRequiredMixin, OEMOrDistributorRequiredMixin, View):

    def post(self, request, pk):
        qs = License.objects.all()

        if request.user.role == "OEM" :
            qs = qs.filter(oem=request.user)

        license_obj = get_object_or_404(qs, pk=pk)
        license_obj.delete()

        messages.success(request, "License deleted successfully")
        return redirect("licenses:licenses-list")
