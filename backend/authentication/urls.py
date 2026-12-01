from django.urls import path

from . import views

urlpatterns = [
    path("login/init/", views.LoginInitView.as_view(), name="login-init"),
    path("login/finalize/", views.LoginFinalizeView.as_view(), name="login-finalize"),
    path("token/refresh/", views.TokenRefreshView.as_view(), name="token-refresh"),
    path("logout/", views.LogoutView.as_view(), name="logout"),
    path("switch-context/", views.SwitchContextView.as_view(), name="switch-context"),
]
