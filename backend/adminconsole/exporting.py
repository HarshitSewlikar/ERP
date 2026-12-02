"""Excel and PDF for a report the caller already has the right to export (6.6)."""

from io import BytesIO

from django.http import HttpResponse
from openpyxl import Workbook
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table


def file_response(fmt: str, title: str, columns: list[str], rows: list[dict], total: int) -> HttpResponse:
    if fmt == "xlsx":
        payload, content_type = _xlsx(title, columns, rows, total)
        extension = "xlsx"
    else:
        payload, content_type = _pdf(title, columns, rows, total)
        extension = "pdf"
    response = HttpResponse(payload, content_type=content_type)
    response["Content-Disposition"] = f'attachment; filename="{title}.{extension}"'
    return response


def _xlsx(title: str, columns: list[str], rows: list[dict], total: int) -> tuple[bytes, str]:
    book = Workbook()
    sheet = book.active
    sheet.title = title[:31] or "Report"
    sheet.append(columns)
    for row in rows:
        sheet.append([_text(row.get(column)) for column in columns])
    sheet.append(["Total", total])
    buffer = BytesIO()
    book.save(buffer)
    return buffer.getvalue(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def _pdf(title: str, columns: list[str], rows: list[dict], total: int) -> tuple[bytes, str]:
    buffer = BytesIO()
    document = SimpleDocTemplate(buffer, pagesize=A4)
    data = [columns]
    data.extend([_text(row.get(column)) for column in columns] for row in rows[:80])
    data.append(["Total", str(total)])
    document.build([Table(data)])
    return buffer.getvalue(), "application/pdf"


def _text(value) -> str:
    if value is None:
        return ""
    return str(value)
