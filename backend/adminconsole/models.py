"""The admin audit trail. The table already exists: managed = False (house rule 1)."""

from django.db import models


class RightsSnapshot(models.Model):
    """erp_rights_snapshot: the before-image of a rights save, so the save can be undone (6.6)."""

    id = models.BigAutoField(primary_key=True)
    role_id = models.IntegerField()
    role_name = models.CharField(max_length=50)
    taken_at = models.DateTimeField()
    taken_by = models.CharField(max_length=150)
    reason = models.CharField(max_length=500)
    change_request_id = models.BigIntegerField(null=True, blank=True)
    rows = models.TextField()

    class Meta:
        managed = False
        db_table = "erp_rights_snapshot"


class AdminAudit(models.Model):
    id = models.BigAutoField(primary_key=True)
    at = models.DateTimeField()
    actor_id = models.IntegerField(null=True, blank=True)
    actor_name = models.CharField(max_length=150)
    capability = models.CharField(max_length=64)
    action = models.CharField(max_length=40)
    target_type = models.CharField(max_length=40)
    target_id = models.CharField(max_length=150)
    target_label = models.CharField(max_length=200)
    before = models.TextField(null=True, blank=True)
    after = models.TextField(null=True, blank=True)
    changes = models.TextField(null=True, blank=True)
    reason = models.CharField(max_length=500)
    request_id = models.CharField(max_length=64)
    ip = models.CharField(max_length=45)
    method = models.CharField(max_length=10)
    path = models.CharField(max_length=300)
    profcen_cd = models.CharField(max_length=10)
    prev_hash = models.CharField(max_length=64)
    row_hash = models.CharField(max_length=64)

    class Meta:
        managed = False
        db_table = "erp_admin_audit"
