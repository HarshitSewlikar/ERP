from django.urls import path

from .views import MaterialsDashboardView

urlpatterns = [
    path("dashboard/", MaterialsDashboardView.as_view(), name="materials-dashboard"),
]
