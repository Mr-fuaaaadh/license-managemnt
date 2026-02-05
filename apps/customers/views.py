from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import View
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q

from apps.accounts.models import User, CustomerProfile
from .forms import CustomerForm
from apps.accounts.permissions import DistributorOrPartnersRequiredMixin



class CustomerCreateView(LoginRequiredMixin, DistributorOrPartnersRequiredMixin, View):
    template_name = "customers/customer_add.html"

    def get(self, request):
        form = CustomerForm()
        return render(request, self.template_name, {"form": form})

    @transaction.atomic
    def post(self, request):
        form = CustomerForm(request.POST)

        if form.is_valid():
            form.save(created_by=request.user)
            messages.success(request, "Customer created successfully")
            return redirect("customers:customer-list")

        messages.error(request, "Please correct the errors below")
        return render(request, self.template_name, {"form": form})





class CustomerDeleteView(LoginRequiredMixin, DistributorOrPartnersRequiredMixin, View):

    def post(self, request, pk):
        customer = get_object_or_404(
            CustomerProfile,
            user__id=pk,
            user__role="CUSTOMER",
            user__is_deleted=False,        )

        customer.user.delete()
        messages.success(request, "Customer deleted successfully")

        return redirect("customers:customer-list")




class CustomerListView(LoginRequiredMixin, DistributorOrPartnersRequiredMixin, View):
    template_name = "customers/customer_list.html"

    def get(self, request):
        customers = CustomerProfile.objects.select_related("user").filter(
            user__role="CUSTOMER",
            user__is_deleted=False,
            created_by=request.user
        )

        # 🔍 SEARCH (company, email, username, phone)
        search = request.GET.get("search")
        if search:
            customers = customers.filter(
                Q(company_name__icontains=search) |
                Q(email__icontains=search) |
                Q(contact_number__icontains=search) |
                Q(user__username__icontains=search)
            )

        # 🌍 FILTER: Country
        country = request.GET.get("country")
        if country:
            customers = customers.filter(country__iexact=country)

        # 🔄 FILTER: Status
        status = request.GET.get("status")
        if status == "active":
            customers = customers.filter(user__is_active=True)
        elif status == "inactive":
            customers = customers.filter(user__is_active=False)

        # ↕ SORTING
        sort = request.GET.get("sort", "-created_at")

        allowed_sorts = [
            "company_name",
            "-company_name",
            "created_at",
            "-created_at",
            "email",
            "-email",
        ]

        if sort in allowed_sorts:
            customers = customers.order_by(sort)

        # 📄 PAGINATION
        paginator = Paginator(customers, 10)
        page_number = request.GET.get("page")
        page_obj = paginator.get_page(page_number)

        return render(request, self.template_name, {
            "customers": page_obj,
            "page_obj": page_obj,
            "is_paginated": page_obj.has_other_pages(),
            "request": request,  # important for template
        })





class CustomerUpdateView(LoginRequiredMixin, DistributorOrPartnersRequiredMixin, View):
    template_name = "customers/customer_update.html"

    def get(self, request, pk):
        customer = get_object_or_404(
            CustomerProfile,
            user__id=pk,
            user__role="CUSTOMER",
            user__is_deleted=False,
            created_by=request.user
        )

        form = CustomerForm(instance=customer, initial={
            "username": customer.user.username,
            "email": customer.user.email,
        })

        return render(request, self.template_name, {"form": form})

    @transaction.atomic
    def post(self, request, pk):
        customer = get_object_or_404(
            CustomerProfile,
            pk=pk,
            user__role="CUSTOMER",
            user__is_deleted=False,
            created_by=request.user
        )

        form = CustomerForm(request.POST, instance=customer)

        if form.is_valid():
            customer.user.username = form.cleaned_data["username"]
            customer.user.email = form.cleaned_data["email"]
            customer.user.save()

            form.save()
            messages.success(request, "Customer updated successfully")
            return redirect("customers:customer-list")

        messages.error(request, "Update failed")
        return render(request, self.template_name, {"form": form})



