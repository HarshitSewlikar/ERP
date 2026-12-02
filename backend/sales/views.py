from rest_framework.response import Response
from rest_framework.views import APIView

from core import scoping
from core.permissions import HasMenuCRUDPermission
from core.schema import documented

from .dashboard import figures


@documented("sales")
class SalesDashboardView(APIView):
    permission_classes = [HasMenuCRUDPermission]
    module_code = "sales"
    form_name = "SalesDashboard"

    def get(self, request):
        context = scoping.session_context(request)
        return Response(figures(request.user, context.profcen_cd, context.fy))
