from django.urls import path

from . import views

urlpatterns = [
    path("me/", views.MeView.as_view(), name="me"),
    path("me/rights/", views.MyRightsView.as_view(), name="me-rights"),
    path("me/change-password/", views.ChangePasswordView.as_view(), name="me-change-password"),
]
