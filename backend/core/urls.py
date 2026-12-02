from django.urls import path

from . import views

urlpatterns = [
    path("health/", views.health, name="health"),
    path("core/company/", views.company, name="company"),
]
