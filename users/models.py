from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone
from django.db import models
from django.utils.translation import gettext_lazy as _


class UserManager(BaseUserManager):
    def create_user(self, email, mallid, password=None, **extra_fields):
        if not email:
            raise ValueError('The given email must be set')
        if not mallid:
            raise ValueError('The given mallid must be set')
        user = self.model(email=email, mallid=mallid, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user


class User(AbstractBaseUser, PermissionsMixin):
    email = models.CharField(max_length=255, unique=True)
    mallid = models.CharField(max_length=100, unique=True)
    active = models.BooleanField(default=True)
    is_staff = models.BooleanField(
        _("staff status"),
        default=False,
        help_text=_("Designates whether the user can log into this admin site."),
    )
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['mallid']
    related_name = 'tb_user'

    def __str__(self):
        return self.email

    class Meta:
        db_table = 'tb_user'


class Manager(models.Model):
    no = models.AutoField(primary_key=True, db_comment='Unique number')
    level = models.CharField(max_length=1)
    auth = models.CharField(max_length=255)
    admin_id = models.CharField(max_length=50, db_comment='Administrator ID')
    pwd = models.CharField(max_length=64, db_comment='Administrator password')
    name = models.CharField(max_length=50, db_comment='Administrator name')
    team1 = models.IntegerField(db_comment='belong')
    team2 = models.IntegerField(db_comment='belong')
    position = models.CharField(max_length=20, db_comment='rank')
    birth = models.CharField(max_length=15, db_comment='birth date')
    phone = models.CharField(max_length=15, db_comment='phone number')
    cell = models.CharField(max_length=15, db_comment='cell phone')
    email = models.CharField(max_length=200, db_comment='email')
    address = models.CharField(max_length=255, db_comment='address')
    reg_date = models.IntegerField(db_comment='Registration date (Timestamp)')
    membersearch = models.TextField()
    ordersearch = models.TextField()
    ver = models.CharField(max_length=1)
    ssokey = models.CharField(db_column='ssoKey', max_length=128, db_comment='SSO linkage key')
    partner_no = models.CharField(max_length=20)
    cfg_receive = models.CharField(max_length=1, blank=True, null=True)
    cfg_confirm = models.CharField(max_length=1, blank=True, null=True)
    cfg_receive_regdate = models.IntegerField(blank=True, null=True)
    cfg_confirm_regdate = models.IntegerField(blank=True, null=True)
    access_lock = models.CharField(max_length=1)
    access_count = models.IntegerField()
    hash = models.CharField(max_length=64)
    expire_pwd = models.DateField()

    class Meta:
        db_table = 'wm_mng'
        db_table_comment = 'Manager'
