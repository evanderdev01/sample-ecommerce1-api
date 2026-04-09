from django.db import models


class Emoney(models.Model):
    no = models.AutoField(primary_key=True, db_comment='Unique number')
    member_no = models.IntegerField(db_comment='Member unique number')
    member_id = models.CharField(max_length=50, blank=True, null=True)
    member_name = models.CharField(max_length=10, db_comment='Member name')
    title = models.CharField(max_length=100, db_comment='Processing details')
    amount = models.FloatField(db_comment='deposit')
    ctype = models.CharField(max_length=1, db_comment='Payment/Return (+:Payment, -:Return)')
    mtype = models.CharField(max_length=2, db_comment='Category _config/set.common.php See $milage_title')
    member_emoney = models.FloatField(db_comment='member deposit')
    reg_date = models.IntegerField(db_comment='Processing date (Timestamp)')
    admin_id = models.CharField(max_length=50, db_comment='Administrator ID')

    class Meta:
        db_table = 'wm_emoney'
        db_table_comment = 'Deposit'
