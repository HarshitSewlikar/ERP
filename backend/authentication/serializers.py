"""Shapes of the sign-in requests and answers. Rules live in services/signin.py, not here (house rule 6)."""

from rest_framework import serializers


class LoginInitRequest(serializers.Serializer):
    user_name = serializers.CharField(max_length=150, trim_whitespace=True)
    password = serializers.CharField(max_length=128, trim_whitespace=False)


class LoginFinalizeRequest(LoginInitRequest):
    profcen_cd = serializers.CharField(max_length=3)
    financial_year = serializers.CharField(max_length=7, help_text="The FROM_DATE of the year, e.g. 04/2026")
    new_password = serializers.CharField(max_length=128, required=False, allow_blank=True, trim_whitespace=False)
    confirm_password = serializers.CharField(max_length=128, required=False, allow_blank=True, trim_whitespace=False)


class ProfitCentreChoice(serializers.Serializer):
    profcen_cd = serializers.CharField()
    profcen_desc = serializers.CharField()


class FinancialYearChoice(serializers.Serializer):
    from_date = serializers.CharField()
    to_date = serializers.CharField()
    display_value = serializers.CharField()


class LoginInitResponse(serializers.Serializer):
    available_roles = serializers.ListField(child=serializers.CharField())
    eligible_profit_centers = ProfitCentreChoice(many=True)
    financial_years = FinancialYearChoice(many=True)
    must_change_password = serializers.BooleanField()


class LoginFinalizeResponse(serializers.Serializer):
    access = serializers.CharField()
    refresh_in_cookie = serializers.BooleanField()
    session_timeout = serializers.IntegerField(help_text="Seconds")


class SessionContextChoice(serializers.Serializer):
    profcen_cd = serializers.CharField()
    financial_year = serializers.CharField(help_text='The token claim, e.g. "04/2026-03/2027"')


class SwitchContextChoices(serializers.Serializer):
    current = SessionContextChoice()
    eligible_profit_centers = ProfitCentreChoice(many=True)
    financial_years = FinancialYearChoice(many=True)


class SwitchContextRequest(serializers.Serializer):
    profcen_cd = serializers.CharField(max_length=3)
    financial_year = serializers.CharField(max_length=7, help_text="The FROM_DATE of the year, e.g. 04/2025")
