"""Units, years, switches and policies. Existing tables only: every model is managed = False (house rule 1).

PARAMETER, material_para, audit and the number registers are reached through raw SQL (core.db).
"""

from django.db import models
from django.utils import timezone


class ProfitCentre(models.Model):
    """profcen. Only the columns Priority 1 reads or edits are mapped; rows are never inserted (6.6)."""

    profcen_cd = models.CharField(max_length=3, primary_key=True, db_column="PROFCEN_CD")
    desc = models.CharField(max_length=70, null=True, blank=True, db_column="DESC")
    inuse_flag = models.CharField(max_length=1, null=True, blank=True, db_column="INUSE_FLAG")
    state = models.CharField(max_length=30, null=True, blank=True, db_column="State")
    add1 = models.CharField(max_length=50, null=True, blank=True, db_column="ADD1")
    add2 = models.CharField(max_length=50, null=True, blank=True, db_column="ADD2")
    city = models.CharField(max_length=20, null=True, blank=True, db_column="CITY")
    pin = models.CharField(max_length=10, null=True, blank=True, db_column="PIN")
    phone = models.CharField(max_length=30, null=True, blank=True, db_column="PHONE")
    email = models.CharField(max_length=50, null=True, blank=True, db_column="EMAIL")
    country = models.CharField(max_length=20, null=True, blank=True, db_column="COUNTRY")
    company_name = models.CharField(max_length=100, null=True, blank=True)
    gst_no = models.CharField(max_length=20, null=True, blank=True, db_column="GST_NO")
    prov_gst_id = models.CharField(max_length=20, null=True, blank=True, db_column="PROV_GST_ID")
    short_desc = models.CharField(max_length=10, null=True, blank=True)
    srno = models.IntegerField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = "profcen"

    @property
    def in_use(self) -> bool:
        return (self.inuse_flag or "").strip().upper() == "Y"


class FinancialYearRow(models.Model):
    """Finance_year: FROM_DATE '04/2026', TO_DATE '03/2027'. The date range comes from core.fy only."""

    from_date = models.CharField(max_length=7, primary_key=True, db_column="FROM_DATE")
    to_date = models.CharField(max_length=7, null=True, blank=True, db_column="TO_DATE")
    user_name = models.CharField(max_length=15, null=True, blank=True)
    inuse_flag = models.CharField(max_length=1, null=True, blank=True)

    class Meta:
        managed = False
        db_table = "Finance_year"

    @property
    def in_use(self) -> bool:
        return (self.inuse_flag or "").strip().upper() == "Y"


class ModuleInfo(models.Model):
    """Module_Info: AFlag 'Y' switches a module's MIS tab on (6.8)."""

    module_name = models.CharField(max_length=50, primary_key=True, db_column="ModuleName")
    aflag = models.CharField(max_length=50, null=True, blank=True, db_column="AFlag")
    valid_date = models.DateTimeField(null=True, blank=True)
    valid_flag = models.CharField(max_length=1, null=True, blank=True)

    class Meta:
        managed = False
        db_table = "Module_Info"


class FeatureFlag(models.Model):
    """erp_feature_flag: profcen_cd NULL applies to all units; a unit's own row overrides it."""

    id = models.BigAutoField(primary_key=True)
    key = models.CharField(max_length=64)
    profcen_cd = models.CharField(max_length=10, null=True, blank=True)
    enabled = models.BooleanField(default=False)
    note = models.CharField(max_length=200, default="")
    updated_by = models.CharField(max_length=150, default="")
    updated_at = models.DateTimeField(default=timezone.now)

    class Meta:
        managed = False
        db_table = "erp_feature_flag"


class AdminPolicy(models.Model):
    id = models.BigAutoField(primary_key=True)
    key = models.CharField(max_length=64, unique=True)
    value = models.CharField(max_length=200)
    updated_by = models.CharField(max_length=150, default="")
    updated_at = models.DateTimeField(default=timezone.now)
    reason = models.CharField(max_length=500, default="")

    class Meta:
        managed = False
        db_table = "erp_admin_policy"
