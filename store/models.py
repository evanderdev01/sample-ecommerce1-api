from django.db import models


class Store(models.Model):
    no = models.AutoField(primary_key=True, db_comment='Unique number')
    code = models.CharField(unique=True, max_length=30)
    name = models.CharField(max_length=100)
    reg_date = models.IntegerField()

    class Meta:
        db_table = 'wm_store'


class PartnerShop(models.Model):
    no = models.AutoField(primary_key=True, db_comment='Unique number')
    stat = models.CharField(max_length=1, db_comment='1. Application 2. Normal 3. Hold 4. Expired')
    corporate_name = models.CharField(max_length=100, blank=True, null=True, db_comment='Company name')
    biz_num = models.CharField(max_length=20, db_comment='Business Number')
    com_num = models.CharField(max_length=20, db_comment='Mail order report number')
    service_type1 = models.CharField(max_length=20, db_comment='Business type')
    service_type2 = models.CharField(max_length=20, db_comment='Sectors')
    ceo = models.CharField(max_length=20, db_comment='Representative')
    zipcode = models.CharField(max_length=7, db_comment='Zip code')
    addr1 = models.CharField(max_length=150, db_comment='Address 1')
    addr2 = models.CharField(max_length=150, db_comment='Address 2')
    email = models.CharField(max_length=50, db_comment='Email')
    cell = models.CharField(max_length=30, db_comment='contact')
    siteurl = models.CharField(max_length=50, db_comment='Website address')
    title = models.CharField(max_length=200, db_comment='Title')
    content = models.TextField(db_comment='Detail')
    bank_name = models.CharField(max_length=20, db_comment='Account holder')
    bank = models.CharField(max_length=20, db_comment='Name of bank')
    bank_account = models.CharField(max_length=20, db_comment='Account number')
    partner_rate = models.CharField(max_length=50, db_comment='Commission rate')
    dates = models.IntegerField(db_comment='Contract start date')
    datee = models.IntegerField(db_comment='Contract end date')
    account_dates = models.CharField(max_length=20, db_comment='Settlement date')
    updir = models.CharField(max_length=25, db_comment='File path')
    upfile1 = models.CharField(max_length=255, db_comment='File name')
    reg_date = models.IntegerField(db_comment='Registration date')
    partner_sms_use = models.CharField(max_length=1)
    partner_sms = models.CharField(max_length=50)
    partner_email = models.CharField(max_length=50)
    partner_email_use = models.CharField(max_length=1)
    night_sms_start = models.CharField(max_length=2)
    night_sms_end = models.CharField(max_length=2)

    class Meta:
        db_table = 'wm_partner_shop'
        db_table_comment = 'Store information'
