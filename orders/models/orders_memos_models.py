from django.db import models


class OrderMemo(models.Model):
    no = models.AutoField(primary_key=True, db_comment='Unique number')
    admin_no = models.IntegerField(db_comment='Administrator unique number')
    admin_id = models.CharField(max_length=50, db_comment='Administrator ID')
    ono = models.CharField(max_length=30)
    content = models.TextField(db_comment='Detail')
    type = models.CharField(max_length=1)
    importance = models.CharField(max_length=1, db_comment='Note importance')
    reg_date = models.IntegerField(db_comment='Date Created')
    partner_no = models.IntegerField(db_comment='Writing Partner')

    class Meta:
        db_table = 'wm_order_memo'
        db_table_comment = 'Order notes'
