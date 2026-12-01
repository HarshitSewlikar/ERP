from rest_framework import viewsets


class ERPViewSet(viewsets.GenericViewSet):
    """Base of every business endpoint. Each one declares the screen it belongs to (section 4.3):

    module_code   Menu_Master.Module of the screen
    form_name     Menu_Master.Form_Name; the menu rows whose rights apply
    action_flags  custom actions mapped to a right, e.g. {"first_print": "can_edit", "pdf": "can_print"}

    GET is View, POST is Add, PUT/PATCH is Edit and DELETE is Delete unless action_flags says otherwise.
    """

    module_code: str = ""
    form_name: str = ""
    action_flags: dict[str, str] = {}
