import uuid
from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.contrib import messages
from django.db import transaction
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.utils.dateparse import parse_date
from django.db.models import Q

from apps.core.models import Order, OrderItem
from apps.licenses.models import License
from apps.accounts.models import User
from apps.accounts.permissions import DistributorOrPartnersRequiredMixin





class OrderCreateView(LoginRequiredMixin, DistributorOrPartnersRequiredMixin, View):
    template_name = "orders/order_add.html"

    def get(self, request):
        return render(request, self.template_name, {
            "customers": User.objects.filter(role="CUSTOMER", is_deleted=False),
            "oems": User.objects.filter(role="OEM", is_active=True),
        })

    @transaction.atomic
    def post(self, request):
        customer_id = request.POST.get("customer")
        oem_id = request.POST.get("oem")

        license_ids = request.POST.getlist("license_id[]")
        quantities = request.POST.getlist("quantity[]")

        if not license_ids:
            messages.error(request, "Select at least one license")
            return redirect(request.path)

        customer = get_object_or_404(User, id=customer_id, role="CUSTOMER")
        oem = get_object_or_404(User, id=oem_id, role="OEM")

        order = Order.objects.create(
            order_id=f"ORD-{uuid.uuid4().hex[:8].upper()}",
            distributor=request.user,
            customer=customer,
            oem=oem,
            shipping_name=request.POST.get("shipping_name"),
            shipping_address=request.POST.get("shipping_address"),
            shipping_country=request.POST.get("shipping_country"),
            shipping_phone=request.POST.get("shipping_phone"),
            status="PENDING"
        )

        for license_id, qty in zip(license_ids, quantities):
            qty = int(qty or 0)
            if qty <= 0:
                continue

            license_obj = get_object_or_404(
                License,
                id=license_id,
                oem=oem,
                is_active=True
            )

            OrderItem.objects.create(
                order=order,
                license=license_obj,
                quantity=qty,
                unit_price=license_obj.selling_price
            )

        order.calculate_totals()

        messages.success(request, "Order created successfully")
        return redirect("orders:order-list")



class OrderListView(LoginRequiredMixin, DistributorOrPartnersRequiredMixin, View):
    template_name = "orders/order_list.html"
    paginate_by = 10

    SORT_WHITELIST = {
        "newest": "-created_at",
        "oldest": "created_at",
        "amount_desc": "-grand_total",
        "amount_asc": "grand_total",
    }

    def get_queryset_by_role(self, request):
        user = request.user

        if user.role == "DISTRIBUTOR":
            return Order.objects.select_related(
                "customer", "oem", "distributor"
            ).all()

        if user.role == "PARTNER":
            return Order.objects.select_related(
                "customer", "oem", "distributor"
            ).filter(customer__parent=user)

        if user.role == "CUSTOMER":
            return Order.objects.select_related(
                "oem", "customer", "distributor"
            ).filter(customer=user)

        if user.role == "OEM":
            return Order.objects.select_related(
                "customer", "partner", "distributor"
            ).filter(oem=user)

        return Order.objects.none()

    def get(self, request):
        orders = self.get_queryset_by_role(request)

        # 🔍 SEARCH
        search = request.GET.get("search")
        if search:
            orders = orders.filter(
                Q(order_id__icontains=search) |
                Q(customer__username__icontains=search) |
                Q(customer__email__icontains=search) |
                Q(oem__username__icontains=search)
            )

        # 🎯 STATUS FILTER
        status = request.GET.get("status")
        if status:
            orders = orders.filter(status=status)

        # 🏭 OEM FILTER (skip for OEM users)
        oem = request.GET.get("oem")
        if oem and request.user.role != "OEM":
            orders = orders.filter(oem_id=oem)

        # 📅 DATE FILTER
        start_date = parse_date(request.GET.get("start_date", ""))
        end_date = parse_date(request.GET.get("end_date", ""))

        if start_date:
            orders = orders.filter(created_at__date__gte=start_date)
        if end_date:
            orders = orders.filter(created_at__date__lte=end_date)

        # 💰 AMOUNT FILTER
        min_amount = request.GET.get("min_amount")
        max_amount = request.GET.get("max_amount")

        if min_amount:
            orders = orders.filter(grand_total__gte=min_amount)
        if max_amount:
            orders = orders.filter(grand_total__lte=max_amount)

        # ↕ SORT
        sort_key = request.GET.get("sort", "newest")
        orders = orders.order_by(
            self.SORT_WHITELIST.get(sort_key, "-created_at")
        )

        # 📄 PAGINATION
        paginator = Paginator(orders, self.paginate_by)
        page_obj = paginator.get_page(request.GET.get("page"))

        return render(request, self.template_name, {
            "orders": page_obj,
            "page_obj": page_obj,
            "is_paginated": page_obj.has_other_pages(),
            "oems": User.objects.filter(role="OEM"),
            "filters": request.GET,
        })




@login_required
def ajax_load_oem_licenses(request):
    oem_id = request.GET.get("oem_id")

    licenses = License.objects.filter(
        oem_id=oem_id,
        is_active=True
    ).values(
        "id",
        "license_name",
        "selling_price",
        "validity_days"
    )

    return JsonResponse(list(licenses), safe=False)


class OrderDetailView(LoginRequiredMixin, DistributorOrPartnersRequiredMixin, View):
    template_name = "orders/order_detail.html"

    def get(self, request, pk):
        order = get_object_or_404(
            Order.objects.prefetch_related("items__license"),
            id=pk,
            distributor=request.user
        )

        return render(request, self.template_name, {
            "order": order
        })




class OrderDeleteView(LoginRequiredMixin, DistributorOrPartnersRequiredMixin, View):

    def post(self, request, pk):
        order = get_object_or_404(
            Order,
            id=pk,
            distributor=request.user,
            status="DRAFT"
        )

        order.delete()
        messages.success(request, "Order deleted successfully")
        return redirect("orders:order-list")




class OrderConfirmView(LoginRequiredMixin, DistributorOrPartnersRequiredMixin, View):

    @transaction.atomic
    def post(self, request, pk):
        order = get_object_or_404(
            Order,
            id=pk,
            distributor=request.user
        )

        if order.status != "PENDING":
            messages.error(request, "Only pending orders can be confirmed")
            return redirect("orders:order-detail", pk=pk)

        order.status = "CONFIRMED"
        order.save(update_fields=["status"])

        messages.success(request, "Order confirmed successfully")
        return redirect("orders:order-detail", pk=pk)




class OrderCancelView(LoginRequiredMixin, DistributorOrPartnersRequiredMixin, View):

    @transaction.atomic
    def post(self, request, pk):
        order = get_object_or_404(
            Order,
            id=pk,
            distributor=request.user
        )

        if order.status == "PAID":
            messages.error(request, "Paid orders cannot be cancelled")
            return redirect("orders:order-detail", pk=pk)

        if order.status == "CANCELLED":
            messages.warning(request, "Order already cancelled")
            return redirect("orders:order-detail", pk=pk)

        order.status = "CANCELLED"
        order.save(update_fields=["status"])

        messages.success(request, "Order cancelled successfully")
        return redirect("orders:order-detail", pk=pk)
