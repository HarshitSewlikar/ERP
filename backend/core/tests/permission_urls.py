"""Test-only endpoints declared like the real P2 screens will be (section 4.3)."""

from django.urls import include, path
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.routers import SimpleRouter

from core.permissions import HasMenuCRUDPermission
from core.viewsets import ERPViewSet
from erp_project.urls import urlpatterns as real_urlpatterns


class _Probe(ERPViewSet):
    permission_classes = [HasMenuCRUDPermission]

    def list(self, request):
        return Response({"seen": "list"})

    def create(self, request):
        return Response({"seen": "create"}, status=201)

    def update(self, request, pk=None):
        return Response({"seen": "update"})

    def partial_update(self, request, pk=None):
        return Response({"seen": "partial_update"})

    def destroy(self, request, pk=None):
        return Response(status=204)


class InvoiceProbe(_Probe):
    module_code = "sales"
    form_name = "frmInvoice"
    action_flags = {"approve": "can_approve", "pdf": "can_pdf", "excel": "can_excel"}

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        return Response({"seen": "approve"})

    @action(detail=True, methods=["get"])
    def pdf(self, request, pk=None):
        return Response({"seen": "pdf"})

    @action(detail=True, methods=["get"])
    def excel(self, request, pk=None):
        return Response({"seen": "excel"})


class UnknownFormProbe(_Probe):
    module_code = "sales"
    form_name = "frmNoSuchScreen"


class NoFormProbe(_Probe):
    module_code = "sales"


router = SimpleRouter()
router.register("api/sales/test-invoices", InvoiceProbe, basename="test-invoice")
router.register("api/sales/test-unknown", UnknownFormProbe, basename="test-unknown")
router.register("api/sales/test-noform", NoFormProbe, basename="test-noform")

urlpatterns = [path("", include(router.urls)), *real_urlpatterns]
handler404 = "core.views.not_found"
