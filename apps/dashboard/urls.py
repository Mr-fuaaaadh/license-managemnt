from django.urls import path
from .views import dashboard_view, FeedCreateView, FeedListView, FeedDetailView, FeedDeleteView, FeedUpdateView

app_name = "dashboard"

urlpatterns = [
    path('', dashboard_view, name='dashboard'),
    path("list/", FeedListView.as_view(), name="list"),
    path("create/", FeedCreateView.as_view(), name="create"),
    path("<int:pk>/", FeedDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", FeedUpdateView.as_view(), name="edit"),
    path("<int:pk>/delete/", FeedDeleteView.as_view(), name="delete"),
]