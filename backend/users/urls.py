from django.urls import path

from . import views

urlpatterns = [
    path("me/", views.MeView.as_view(), name="me"),
    path("me/rights/", views.MyRightsView.as_view(), name="me-rights"),
    path("me/change-password/", views.ChangePasswordView.as_view(), name="me-change-password"),
    path("modules/catalogue/", views.ModuleCatalogueView.as_view(), name="module-catalogue"),
    path("modules/", views.MyModulesView.as_view(), name="my-modules"),
    path("menus/by-module/", views.MenuTreeView.as_view(), name="menu-tree"),
    path("epochs/", views.EpochsView.as_view(), name="epochs"),
]
