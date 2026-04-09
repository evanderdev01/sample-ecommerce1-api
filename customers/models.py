from django.db import models


class Member(models.Model):
    no = models.AutoField(primary_key=True, db_comment='Unique number')
    member_id = models.CharField(unique=True, max_length=50)
    pwd = models.CharField(max_length=64, db_comment='Password')
    name = models.CharField(max_length=50, db_comment='Member name')
    jumin = models.CharField(max_length=40)
    email = models.CharField(max_length=50, db_comment='Email')
    phone = models.CharField(max_length=30, db_comment='Phone')
    cell = models.CharField(max_length=30, db_comment='Cellphone')
    zip = models.CharField(max_length=7, db_comment='code')
    addr1 = models.CharField(max_length=100, db_comment='Address 1')
    addr2 = models.CharField(max_length=100, db_comment='Address 2')
    mailing = models.CharField(max_length=1, db_comment='Whether to receive emails (Y, N)')
    sms = models.CharField(max_length=1, db_comment='Whether to receive SMS (Y, N)')
    level = models.IntegerField(db_comment='Membership level unique number')
    ip = models.CharField(max_length=15, db_comment='IP when signing up')
    reg_date = models.IntegerField(db_comment='Date of registration (Timestamp)')
    last_con = models.IntegerField(db_comment='Last access date')
    last_order = models.IntegerField()
    total_con = models.IntegerField(db_comment='Total number of connections')
    total_ord = models.IntegerField(db_comment='Total number of orders')
    milage = models.FloatField(db_comment='Reserves')
    withdraw = models.CharField(max_length=2, db_comment='Whether to request withdrawal (Y, N)')
    withdraw_content = models.TextField(db_comment='Reason for withdrawal')
    recom_member = models.CharField(max_length=20, db_comment='Recommender ID')
    join_ref = models.TextField(db_comment='Sign up path')
    total_prc = models.IntegerField(db_comment='Total order amount')
    birth = models.CharField(max_length=12, db_comment='Date of birth (Y-m-d)')
    birth_type = models.CharField(max_length=5, db_comment='Birthday Type (Yang, Yin)')
    sex = models.CharField(max_length=5, db_comment='Gender (Male Female)')
    nick = models.CharField(max_length=16, db_comment='Nickname')
    emoney = models.FloatField(db_comment='Deposit')
    attend = models.IntegerField()
    mng_memo = models.TextField(db_comment='Administrator notes')
    conversion = models.CharField(max_length=200, db_comment='Advertisement inflow code')
    blacklist = models.IntegerField(db_comment='Blacklisted or not?')
    black_reason = models.TextField(db_comment='Blacklist Reasons')
    reg_email = models.CharField(max_length=1, db_comment='Email Authentication')
    reg_sms = models.CharField(max_length=1, db_comment='Cell phone Certification')
    reg_code = models.CharField(max_length=64, db_comment='Authentication code')
    nations = models.CharField(max_length=30)
    mem_type = models.CharField(max_length=10)
    add_info0 = models.CharField(max_length=100)
    add_info1 = models.CharField(max_length=100)
    add_info2 = models.CharField(max_length=100)
    birthcpn = models.CharField(max_length=4)
    mobile = models.CharField(max_length=10)
    hash = models.CharField(max_length=64)
    mailing_chg_date = models.IntegerField(db_comment='Date and time of change in email reception status')
    mailing_chg_id = models.CharField(max_length=50, db_comment='Email reception status changer ID')
    sms_chg_date = models.IntegerField(db_comment='Date and time of SMS reception status change')
    sms_chg_id = models.CharField(max_length=50, db_comment='ID of person who changed whether to receive SMS')
    whole_mem = models.CharField(max_length=1)
    number_14_limit = models.CharField(db_column='14_limit', max_length=1,
                                       db_comment='Whether you are under 14 years of age')
    number_14_limit_agree = models.CharField(db_column='14_limit_agree', max_length=1,
                                             db_comment='Whether you agree to membership under the age of 14')
    email_reserve = models.CharField(max_length=100, db_comment='ID to change after authentication')
    first_order_milage = models.CharField(max_length=20, db_comment='First purchase reward payment order')
    login_type = models.CharField(max_length=20, db_comment='Sns type')
    number_14_agree_type = models.CharField(db_column='14_agree_type', max_length=1)
    change_pwd_date = models.IntegerField()
    change_pwd_next = models.CharField(max_length=1)
    checker_1 = models.CharField(max_length=1)

    class Meta:
        db_table = 'wm_member'
        db_table_comment = 'Member'


class BizMember(models.Model):
    ref = models.IntegerField(primary_key=True)
    dam = models.CharField(max_length=20)
    biz_num = models.CharField(max_length=12)
    auth = models.CharField(max_length=1)
    owner = models.CharField(max_length=15)
    biz_type1 = models.CharField(max_length=50)
    biz_type2 = models.CharField(max_length=50)
    biz_birthday = models.CharField(max_length=20)

    class Meta:
        db_table = 'wm_biz_member'


class MemberGroup(models.Model):
    no = models.CharField(max_length=1, db_comment='Unique number')
    name = models.CharField(max_length=50, db_comment='group name')
    total_member = models.IntegerField(db_comment='Members')
    use_group = models.CharField(max_length=1, db_comment='Whether to use group (Y, N)')
    free_delivery = models.CharField(max_length=1, db_comment='Free shipping (Y, N)')
    milage = models.FloatField(db_comment='Discount conditions')
    milage2 = models.FloatField(db_comment='Accumulation conditions')
    milage_cash = models.CharField(max_length=1, db_comment='Cash only (Y, N)')
    move_price = models.IntegerField(db_comment='Purchase amount conditions')
    upfile1 = models.CharField(max_length=40, db_comment='image')
    updir = models.CharField(max_length=25, db_comment='image path')
    content = models.TextField()
    move_point = models.IntegerField(db_comment='Point conditions')
    move_add_point = models.IntegerField(db_comment='Promotion Points')
    group_msg = models.TextField(db_comment='login message')
    protect = models.CharField(max_length=1, blank=True, null=True, db_comment='Whether to use grade protection (Y, N)')
    move_qty = models.IntegerField()

    class Meta:
        db_table = 'wm_member_group'
        db_table_comment = 'Member group'


class CustomerConsultation(models.Model):
    no = models.AutoField(primary_key=True, db_comment='Unique number')
    member_no = models.IntegerField(blank=True, null=True, db_comment='Member unique number')
    member_id = models.CharField(max_length=50, blank=True, null=True)
    name = models.CharField(max_length=50, db_comment='Writer')
    ono = models.CharField(max_length=16, blank=True, null=True, db_comment='Order Number')
    cate1 = models.CharField(max_length=2, blank=True, null=True,
                             db_comment='Category 1 See _config/set.common.php $_cust_cate')
    cate2 = models.CharField(max_length=2, blank=True, null=True,
                             db_comment='Category 2 See _config/set.common.php $_cust_cate')
    title = models.CharField(max_length=100, db_comment='Inquiry subject')
    content = models.TextField(db_comment='Inquiry details')
    reg_date = models.IntegerField(db_comment='Creation date (Timestamp)')
    reply = models.TextField(blank=True, null=True, db_comment='Answer contents')
    reply_date = models.IntegerField(blank=True, null=True, db_comment='Response date (Timestamp)')
    reply_ok = models.CharField(max_length=1, db_comment='Whether to answer (Y, N)')
    mail_accept = models.CharField(max_length=1, db_comment='Whether to send mail (Y, N)')
    sms_accept = models.CharField(max_length=1, db_comment='Whether to send text messages (Y, N)')
    phone = models.CharField(max_length=14)
    email = models.CharField(max_length=150)
    updir = models.CharField(max_length=50)
    upfile1 = models.CharField(max_length=100)
    upfile2 = models.CharField(max_length=100)
    reason = models.CharField(max_length=200, db_comment='Reason for claim')
    reply_id = models.CharField(max_length=30)
    mng_memo = models.TextField()

    class Meta:
        db_table = 'wm_cs'
        db_table_comment = '1:1 customer consultation'
