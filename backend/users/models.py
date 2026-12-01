"""Users, roles, rights and menus. Existing tables only: every model is managed = False (house rule 1)."""

from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.db import models
from django.utils import timezone


class UserManager(BaseUserManager):
    def get_by_natural_key(self, username):
        return self.get(user_name=username)


class Role(models.Model):
    id = models.BigAutoField(primary_key=True)
    role_name = models.CharField(max_length=50)
    role_desc = models.CharField(max_length=100, null=True, blank=True)
    scope_type = models.CharField(max_length=20, default="FORM_SCOPED")
    allowed_modules = models.CharField(max_length=200, null=True, blank=True)
    is_superuser_role = models.BooleanField(default=False)
    hr_admin = models.CharField(max_length=1, db_column="HR_Admin", default="N")
    created_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = "role_master_web"

    def __str__(self):
        return self.role_name


class User(AbstractBaseUser):
    """user_master_web. Password hashes are Django's pbkdf2_sha256, so check_password works as is (5.3)."""

    id = models.AutoField(primary_key=True)
    user_name = models.CharField(max_length=200, unique=True)
    role_name = models.CharField(max_length=100)
    role = models.ForeignKey(
        Role,
        db_column="role_id",
        null=True,
        blank=True,
        on_delete=models.DO_NOTHING,
        db_constraint=False,
        related_name="users",
    )
    email = models.CharField(max_length=508, default="")
    profcen_cd = models.CharField(max_length=1000, default="")
    emp_no = models.CharField(max_length=40, null=True, blank=True)
    is_superuser = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    USERNAME_FIELD = "user_name"
    EMAIL_FIELD = "email"
    REQUIRED_FIELDS = ["email"]

    objects = UserManager()

    class Meta:
        managed = False
        db_table = "user_master_web"

    def __str__(self):
        return self.user_name

    @property
    def is_superuser_any(self) -> bool:
        """Section 4.5 step 2: the user's own flag or the role's is_superuser_role."""
        return bool(self.is_superuser or (self.role is not None and self.role.is_superuser_role))


class UserProfcen(models.Model):
    """The units a user may sign in to (section 4.7)."""

    id = models.BigAutoField(primary_key=True)
    user_id = models.IntegerField()
    profcen_cd = models.CharField(max_length=3)
    created_at = models.DateTimeField(null=True, blank=True, default=timezone.now)

    class Meta:
        managed = False
        db_table = "user_profcen"


class UserAccount(models.Model):
    """Per-user account state next to user_master_web; a missing row means 'nothing special'."""

    user_id = models.IntegerField(primary_key=True)
    must_change_password = models.BooleanField(default=False)
    must_change_set_at = models.DateTimeField(null=True, blank=True)
    must_change_set_by = models.CharField(max_length=150, default="")
    password_changed_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(default=timezone.now)
    mfa_device_epoch = models.IntegerField(default=0)
    mfa_enabled_at = models.DateTimeField(null=True, blank=True)
    mfa_last_step = models.BigIntegerField(null=True, blank=True)
    mfa_recovery = models.TextField(default="[]")
    mfa_required_since = models.DateTimeField(null=True, blank=True)
    mfa_secret = models.TextField(default="")
    passkey_user_handle = models.CharField(max_length=64, default="")
    passkeys = models.TextField(default="[]")

    class Meta:
        managed = False
        db_table = "erp_user_account"


class UserStatusHistory(models.Model):
    id = models.BigAutoField(primary_key=True)
    at = models.DateTimeField(default=timezone.now)
    user_id = models.IntegerField()
    user_name = models.CharField(max_length=150)
    status_from = models.CharField(max_length=20)
    status_to = models.CharField(max_length=20)
    event = models.CharField(max_length=30)
    reason = models.CharField(max_length=500, default="")
    actor_id = models.IntegerField(null=True, blank=True)
    actor_name = models.CharField(max_length=150, default="")

    class Meta:
        managed = False
        db_table = "erp_user_status_history"


class Menu(models.Model):
    """Menu_Master: the whole navigation, one row per node (section 4.6)."""

    menu_id = models.IntegerField(primary_key=True, db_column="Menu_id")
    menu_name = models.CharField(max_length=100, db_column="Menu_Name")
    module = models.CharField(max_length=20, db_column="Module")
    menu_level = models.IntegerField(db_column="Menu_Level")
    parent_id = models.CharField(max_length=50, db_column="Parent_Id", default="")
    is_hide = models.CharField(max_length=1, db_column="IsHide", default="N")
    form_name = models.CharField(max_length=255, db_column="Form_Name", null=True, blank=True)
    check_right = models.CharField(max_length=1, db_column="CheckRight", default="Y")
    sr_no = models.IntegerField(db_column="Sr_no", default=0)
    add_separator = models.CharField(max_length=1, db_column="AddSeperator", default="N")
    menu_type = models.CharField(max_length=1, db_column="Menu_Type", default="0")
    is_report = models.CharField(max_length=1, db_column="Is_Report", default="0")
    form_desc = models.CharField(max_length=200, null=True, blank=True)
    route_path = models.CharField(max_length=200, null=True, blank=True)

    class Meta:
        managed = False
        db_table = "Menu_Master"

    def __str__(self):
        return f"{self.menu_id} {self.menu_name}"


class RoleRight(models.Model):
    """right_master_web: one row per (role, menu, unit); 'Y' = given."""

    id = models.AutoField(primary_key=True)
    role_name = models.CharField(max_length=30)
    role_id = models.BigIntegerField(null=True, blank=True)
    menu_id = models.IntegerField()
    profcen_cd = models.CharField(max_length=3)
    module = models.CharField(max_length=20)
    view_right = models.CharField(max_length=1, null=True, blank=True)
    add_right = models.CharField(max_length=1, null=True, blank=True)
    edit_right = models.CharField(max_length=1, null=True, blank=True)
    delete_right = models.CharField(max_length=1, null=True, blank=True)

    class Meta:
        managed = False
        db_table = "right_master_web"


class RightFlags(models.Model):
    """erp_right_flags: the output and approve flags of one right_master_web row (1:1 by right_id)."""

    id = models.BigAutoField(primary_key=True)
    right_id = models.IntegerField(unique=True)
    print_right = models.CharField(max_length=1, null=True, blank=True)
    pdf_right = models.CharField(max_length=1, null=True, blank=True)
    excel_right = models.CharField(max_length=1, null=True, blank=True)
    approve_right = models.CharField(max_length=1, null=True, blank=True)
    updated_by = models.CharField(max_length=150, default="")
    updated_at = models.DateTimeField(default=timezone.now)

    class Meta:
        managed = False
        db_table = "erp_right_flags"


class UserRight(models.Model):
    """erp_user_right: per-user exceptions; 'Y' gives, 'N' takes away, NULL lets the role decide."""

    id = models.BigAutoField(primary_key=True)
    user_id = models.IntegerField()
    menu_id = models.IntegerField()
    profcen_cd = models.CharField(max_length=3)
    view_right = models.CharField(max_length=1, null=True, blank=True)
    add_right = models.CharField(max_length=1, null=True, blank=True)
    edit_right = models.CharField(max_length=1, null=True, blank=True)
    delete_right = models.CharField(max_length=1, null=True, blank=True)
    print_right = models.CharField(max_length=1, null=True, blank=True)
    pdf_right = models.CharField(max_length=1, null=True, blank=True)
    excel_right = models.CharField(max_length=1, null=True, blank=True)
    approve_right = models.CharField(max_length=1, null=True, blank=True)
    updated_by = models.CharField(max_length=150, default="")
    updated_at = models.DateTimeField(default=timezone.now)

    class Meta:
        managed = False
        db_table = "erp_user_right"


class CapabilityGrant(models.Model):
    id = models.BigAutoField(primary_key=True)
    role_id = models.IntegerField()
    role_name = models.CharField(max_length=50)
    capability = models.CharField(max_length=64)
    granted_by = models.CharField(max_length=150, default="")
    granted_at = models.DateTimeField(default=timezone.now)
    note = models.CharField(max_length=200, default="")

    class Meta:
        managed = False
        db_table = "erp_admin_capability_grant"
