from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.db.models import Count
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, CreateView, DetailView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import Feed
from .forms import FeedForm
from apps.core.models import Order
from apps.licenses.models import License
from apps.accounts.models import User   # assuming single User model with role field
from django.contrib.admin.models import LogEntry



@login_required(login_url="oem:login")
def dashboard_view(request):
    latest_orders = (
        Order.objects
        .select_related("customer", "oem")
        .prefetch_related("items__license")
        .order_by("-created_at")[:5]   # last 5 orders
    )

    context = {
        "total_oem": User.objects.filter(role="OEM").count(),
        "feeds" : Feed.objects.filter(is_active=True).order_by("-id")[:10],
        "recent_activities" : LogEntry.objects.select_related("user", "content_type").order_by("-action_time")[:5],
        "total_partners": User.objects.filter(role="PARTNER").count(),
        "total_customers": User.objects.filter(role="CUSTOMER").count(),
        "total_orders": Order.objects.count(),
        "cancel_orders": Order.objects.filter(status="CANCELLED").count(),
        "total_licenses": License.objects.count(),

        "latest_orders": latest_orders,
    }
    return render(request, "dashboard/index.html", context)




# FEED LIST (Timeline)
class FeedListView(LoginRequiredMixin, ListView):
    model = Feed
    template_name = "feeds/feed_list.html"
    context_object_name = "feeds"
    paginate_by = 10

    def get_queryset(self):
        return Feed.objects.filter(is_active=True).order_by("-id")


# CREATE FEED
class FeedCreateView(LoginRequiredMixin, CreateView):
    model = Feed
    form_class = FeedForm
    template_name = "feeds/feed_form.html"
    success_url = reverse_lazy("dashboard:list")

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)


# FEED DETAIL
class FeedDetailView(LoginRequiredMixin, DetailView):
    model = Feed
    template_name = "feeds/feed_detail.html"
    context_object_name = "feed"



class FeedUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Feed
    form_class = FeedForm
    template_name = "feeds/feed_form.html"

    def get_success_url(self):
        return reverse_lazy("dashboard:detail", kwargs={"pk": self.object.pk})

    def test_func(self):
        # Only creator can edit
        return self.request.user == self.get_object().created_by


# FEED DELETE
class FeedDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Feed
    template_name = "feeds/feed_confirm_delete.html"
    success_url = reverse_lazy("dashboard:list")

    def test_func(self):
        # Only creator can delete
        return self.request.user 