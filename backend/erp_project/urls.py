from django.urls import include, path, re_path

from core.views import not_found

urlpatterns = [
    path("api/", include("core.urls")),
    path("api/auth/", include("authentication.urls")),
    path("api/users/", include("users.urls")),
    # Last: an unknown API path answers in the envelope even with DEBUG on.
    re_path(r"^api/", not_found),
]

handler404 = "core.views.not_found"
handler500 = "core.views.server_error"
