from rest_framework import serializers


class RightsFlags(serializers.Serializer):
    can_view = serializers.BooleanField()
    can_add = serializers.BooleanField()
    can_edit = serializers.BooleanField()
    can_delete = serializers.BooleanField()
    can_print = serializers.BooleanField()
    can_pdf = serializers.BooleanField()
    can_excel = serializers.BooleanField()
    can_approve = serializers.BooleanField()


class MyRights(serializers.Serializer):
    profcen_cd = serializers.CharField()
    superuser = serializers.BooleanField()
    menus = serializers.DictField(child=RightsFlags(), help_text='Keyed by Menu_id as text, e.g. "19"')
    forms = serializers.DictField(child=RightsFlags(), help_text='Keyed by upper-case Form_Name, e.g. "FRMINVOICE"')


class MeUser(serializers.Serializer):
    id = serializers.IntegerField()
    user_name = serializers.CharField()
    email = serializers.CharField()
    emp_no = serializers.CharField()
    role_id = serializers.IntegerField(allow_null=True)
    role_name = serializers.CharField()


class MeFlags(serializers.Serializer):
    is_superuser = serializers.BooleanField()
    is_superuser_role = serializers.BooleanField()
    superuser = serializers.BooleanField(help_text="Either of the two (section 4.5 step 2)")
    must_change_password = serializers.BooleanField()


class MeSession(serializers.Serializer):
    profcen_cd = serializers.CharField()
    financial_year = serializers.CharField(help_text='"04/2026-03/2027"')
    fy_label = serializers.CharField(help_text='"2026-27"')
    fy_start = serializers.DateField()
    fy_end = serializers.DateField()


class MeProfitCentre(serializers.Serializer):
    profcen_cd = serializers.CharField()
    profcen_desc = serializers.CharField()
    gst_no = serializers.CharField()
    state = serializers.CharField()


class MeCompany(serializers.Serializer):
    name = serializers.CharField()
    address = serializers.CharField()
    state = serializers.CharField()
    pin = serializers.CharField()
    phone = serializers.CharField()
    email = serializers.CharField()
    pan = serializers.CharField()
    profit_centre = MeProfitCentre()


class Me(serializers.Serializer):
    user = MeUser()
    flags = MeFlags()
    session = MeSession()
    company = MeCompany()
    capabilities = serializers.ListField(child=serializers.CharField())
    feature_flags = serializers.DictField(child=serializers.BooleanField())


class ModuleTile(serializers.Serializer):
    module = serializers.CharField()
    name = serializers.CharField()
    route = serializers.CharField()
    menu_id = serializers.IntegerField()


class MenuNodeOut(serializers.Serializer):
    menu_id = serializers.IntegerField()
    menu_name = serializers.CharField()
    route_path = serializers.CharField()
    is_report = serializers.BooleanField()
    form_name = serializers.CharField()
    permissions = RightsFlags()
    children = serializers.ListField(child=serializers.DictField())


class MenuTree(serializers.Serializer):
    module = serializers.CharField()
    module_root_menu_id = serializers.IntegerField()
    menus = MenuNodeOut(many=True)


class Epochs(serializers.Serializer):
    menus = serializers.CharField(help_text="Changes when menus, rights, roles or users change")


class ChangePasswordRequest(serializers.Serializer):
    current_password = serializers.CharField(max_length=128, trim_whitespace=False)
    new_password = serializers.CharField(max_length=128, trim_whitespace=False)
    confirm_password = serializers.CharField(max_length=128, trim_whitespace=False)
