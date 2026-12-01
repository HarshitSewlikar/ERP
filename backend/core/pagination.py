from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


class ERPPagination(PageNumberPagination):
    """Server paging, 50 a page (section 4.8). The page size is fixed; the client chooses only the page."""

    page_size = 50
    page_query_param = "page"
    page_size_query_param = None

    def get_paginated_response(self, data):
        page = self.page
        return Response(
            {
                "ok": True,
                "data": data,
                "meta": {
                    "page": page.number,
                    "page_size": self.page_size,
                    "total": page.paginator.count,
                    "total_pages": page.paginator.num_pages,
                },
            }
        )

    def get_paginated_response_schema(self, schema):
        return {
            "type": "object",
            "required": ["ok", "data", "meta"],
            "properties": {
                "ok": {"type": "boolean", "enum": [True]},
                "data": schema,
                "meta": {
                    "type": "object",
                    "required": ["page", "page_size", "total", "total_pages"],
                    "properties": {
                        "page": {"type": "integer"},
                        "page_size": {"type": "integer"},
                        "total": {"type": "integer"},
                        "total_pages": {"type": "integer"},
                    },
                },
            },
        }
