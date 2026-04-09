from django.db import models


class Milage(models.Model):
    no = models.AutoField(primary_key=True, db_comment='Unique number')
    member_no = models.IntegerField(db_comment='Member unique number')
    member_id = models.CharField(max_length=50, blank=True, null=True)
    member_name = models.CharField(max_length=10, db_comment='Member name')
    title = models.CharField(max_length=100, db_comment='Briefs')
    amount = models.FloatField(db_comment='Reserves')
    use_amount = models.FloatField()
    ctype = models.CharField(max_length=1, db_comment='Payment/Return (+:Payment, -:Return)')
    mtype = models.CharField(max_length=2, db_comment='Division')
    member_milage = models.FloatField(db_comment='Member savings at the time of processing')
    reg_date = models.IntegerField(db_comment='Processing date (Timestamp)')
    admin_id = models.CharField(max_length=50, db_comment='Processing Manager ID')
    expire_date = models.IntegerField()
    expire = models.CharField(max_length=1)
    expire_sms = models.CharField(max_length=1)
    expire_email = models.CharField(max_length=1)

    class Meta:
        db_table = 'wm_milage'
        db_table_comment = 'Deposit details'
