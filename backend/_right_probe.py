import django, os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "erp_project.settings")
django.setup()
from users.models import RoleRight
rows = RoleRight.objects.filter(role_name__iexact="SALES", menu_id=151)
for row in rows:
    print(repr(row.profcen_cd), row.view_right, row.add_right, row.edit_right)
