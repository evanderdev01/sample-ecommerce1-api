from django.db import models


class Coupon(models.Model):
    no = models.AutoField(primary_key=True, db_comment='Unique number')
    code = models.CharField(max_length=10, db_comment='coupon code')
    name = models.CharField(max_length=200, db_comment='Coupon name')
    updir = models.CharField(max_length=25, db_comment='image path')
    upfile1 = models.CharField(max_length=40, db_comment='image')
    stype = models.CharField(max_length=1, db_comment='Coupon type (1: shopping cart, 2: free shipping)')
    sale_prc = models.IntegerField(db_comment='Discount amount (rate)')
    prc_limit = models.IntegerField(db_comment='Limited usage payment amount')
    sale_limit = models.IntegerField(db_comment='Maximum discount amount')
    rdate_type = models.CharField(max_length=1, db_comment='Issuance period type (1: unlimited, 2: set period)')
    udate_type = models.CharField(
        max_length=1, db_comment='Type of usage period (1: unlimited, 2: set period, 3: from date of issuance)')
    rstart_date = models.CharField(max_length=10, db_comment='Issuance period start date')
    rfinish_date = models.CharField(max_length=10, db_comment='Issuance period end date')
    ustart_date = models.CharField(max_length=10, db_comment='Period start date')
    ufinish_date = models.CharField(max_length=10, db_comment='Usage period end date')
    sale_type = models.CharField(max_length=1, db_comment='Discount type (m: won, p:%, e: number)')
    reg_date = models.IntegerField(db_comment='Registration date (Timestamp)')
    is_type = models.CharField(max_length=1, db_comment='Coupon type (A: online, B: offline)')
    auto_cpn = models.CharField(max_length=1)
    down_hit = models.IntegerField(db_comment='Number of coupon downloads')
    down_type = models.CharField(max_length=2)
    down_grade = models.IntegerField(db_comment='Coupon download rights Membership level by membership level')
    down_gradeonly = models.CharField(
        max_length=1, blank=True, null=True,
        db_comment='Coupon download rights by membership level (Y: level only, N: level or higher can be downloaded)')
    download_limit = models.CharField(
        max_length=1,
        db_comment='Download restrictions (1: unlimited, 2: possible to download again after use, 3: limited)')
    download_limit_ea = models.IntegerField(db_comment='Limited download quantity')
    use_limit = models.CharField(
        max_length=1,
        db_comment='Duplicate discount (1: Coupon discount is not provided for discounted products, '
                   '2: Coupon cannot be used if there is even one discounted product)')
    release_limit = models.CharField(max_length=1, db_comment='Issuance limit (1: unlimited, 2: limited)')
    release_limit_ea = models.IntegerField(db_comment='Limited quantity issued')
    auth_code = models.TextField(db_comment='Unique code for each coupon')
    attachtype = models.IntegerField(
        db_comment='Discount target (0: Applies to all, 1: Applies to designated category, '
                   '2: Applies to designated product, 3: Excludes designated category, 4: Excludes designated product)')
    attach_items = models.TextField(db_comment='Selected items eligible for discount')
    is_birth = models.CharField(max_length=1, db_comment='Automatic coupon for birthday (Y, N)')
    udate_limit = models.IntegerField(db_comment='Period of use (up to days)')
    device = models.CharField(max_length=10, db_comment='Available devices')
    pay_type = models.IntegerField()
    place = models.CharField(max_length=10)
    explain = models.TextField()
    partner_type = models.CharField(max_length=1, db_comment='0.All 1.Headquarters 2.Partners, 3.Headquarters,Partners')
    partner_no = models.IntegerField(db_comment='Applicable store partner')
    partner_fee = models.FloatField(db_comment='Partner contribution rate')
    weeks = models.CharField(max_length=13, blank=True, null=True)
    sale_prc_over = models.CharField(max_length=1)
    cpn_option = models.CharField(max_length=500)
    down_msg = models.CharField(max_length=200, db_comment='Message when downloading')
    buy_prcs = models.IntegerField(db_comment='Minimum required payment amount')
    buy_prce = models.IntegerField(db_comment='Maximum required payment amount')

    class Meta:
        db_table = 'wm_coupon'
        db_table_comment = 'coupon'


class CouponLog(models.Model):
    no = models.AutoField(primary_key=True, db_comment='Unique number')
    cno = models.IntegerField(db_comment='Coupon unique number')
    is_type = models.CharField(max_length=1, blank=True, null=True, db_comment='Type (A:Online, B:Offline)')
    cname = models.CharField(max_length=100, db_comment='Coupon name')
    stat = models.CharField(max_length=1, db_comment='situation')
    admin_id = models.CharField(max_length=50, db_comment='Administrator ID')
    admin_no = models.IntegerField(db_comment='Administrator unique number')
    content = models.TextField(db_comment='Result details')
    ip = models.CharField(max_length=20, db_comment='IP')
    reg_date = models.IntegerField(db_comment='Processing date (Timestamp)')

    class Meta:
        db_table = 'wm_coupon_log'
        db_table_comment = 'Coupon execution log'
