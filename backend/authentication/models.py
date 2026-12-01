"""Sign-in records. Existing tables only: every model is managed = False (house rule 1)."""

from django.db import models
from django.utils import timezone


class LoginEvent(models.Model):
    """erp_user_login_event: every sign-in outcome (section 4.4). Every column is NOT NULL: send '' not NULL."""

    SUCCESS = "success"
    FAILURE = "failure"
    LOCKOUT = "lockout"
    LOGOUT = "logout"
    SWITCH = "switch"

    id = models.BigAutoField(primary_key=True)
    at = models.DateTimeField(default=timezone.now)
    user_id = models.IntegerField(null=True, blank=True)
    user_name = models.CharField(max_length=150)
    event = models.CharField(max_length=20)
    detail = models.CharField(max_length=40, default="")
    ip = models.CharField(max_length=45, default="")
    user_agent = models.CharField(max_length=300, default="")
    session_id = models.CharField(max_length=32, default="")
    profcen_cd = models.CharField(max_length=10, default="")
    financial_year = models.CharField(max_length=30, default="")
    request_id = models.CharField(max_length=64, default="")

    class Meta:
        managed = False
        db_table = "erp_user_login_event"


class LoginLockout(models.Model):
    user_name = models.CharField(max_length=150, primary_key=True)
    failures = models.IntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)
    last_failure_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(default=timezone.now)

    class Meta:
        managed = False
        db_table = "erp_login_lockout"
