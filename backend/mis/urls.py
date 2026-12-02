from django.urls import path

from .views import MisView

urlpatterns = [
    path("summary/", MisView.as_view(), name="mis-summary"),
    path("summary/<str:tab_key>/", MisView.as_view(), name="mis-tab"),
]
