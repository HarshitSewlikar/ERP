from django.urls import include, path, re_path

from core.views import not_found

urlpatterns = [
    path("api/", include("core.urls")),
    path("api/auth/", include("authentication.urls")),
    path("api/users/", include("users.urls")),
    path("api/admin/", include("adminconsole.urls")),
    path("api/materials/", include("materials.urls")),
    path("api/sales/", include("sales.urls")),
    path("api/mis/", include("mis.urls")),
    # Last: an unknown API path answers in the envelope even with DEBUG on.
    re_path(r"^api/", not_found),
]

handler404 = "core.views.not_found"
handler500 = "core.views.server_error"
