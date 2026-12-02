from django.urls import path

from .views import SalesDashboardView

urlpatterns = [
    path("dashboard/", SalesDashboardView.as_view(), name="sales-dashboard"),
]
