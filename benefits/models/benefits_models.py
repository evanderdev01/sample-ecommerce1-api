from django.db import models


# class Promotion(models.Model):
#     no = models.AutoField(primary_key=True, db_comment='Promotion number')
#     promotion_nm = models.CharField(max_length=200, db_comment='Promotion name')
#     content = models.TextField(db_comment='Main text')
#     m_content = models.TextField(db_comment='Mobile body')
#     use_m_content = models.CharField(max_length=1, db_comment='Y: Use mobile text, N: Do not use mobile text')
#     period_type = models.CharField(max_length=1, db_comment='Y:Limited, N:Unlimited')
#     date_start = models.DateTimeField(db_comment='Start date and time of progress period')
#     date_end = models.DateTimeField(db_comment='Date and time of end of progress period')
#     use_yn = models.CharField(max_length=1, db_comment='Y: Used, N: Not used')
#     sort = models.IntegerField(db_comment='Sort order')
#     admin_no = models.IntegerField(db_comment='Admin no')
#     admin_id = models.CharField(max_length=50, db_comment='Admin ID')
#     reg_date = models.DateTimeField(db_comment='Registration date')
#
#     class Meta:
#         db_table = 'wm_promotion_list'
#         db_table_comment = 'Promotional exhibition'


class Event(models.Model):
    no = models.AutoField(primary_key=True)
    event_name = models.CharField(max_length=100, db_comment='Event name')
    event_begin = models.IntegerField(db_comment='Event start date')
    event_finish = models.IntegerField(db_comment='Event end date')
    event_use = models.CharField(max_length=1, db_comment='Event use Y. Used N. Not used')
    event_min_pay = models.PositiveIntegerField(db_comment='Minimum payment amount')
    event_obj = models.CharField(max_length=1, db_comment='Target 1. All 2. Members 3. Corporate members')
    event_type = models.CharField(max_length=1, db_comment='Event method 1. Accumulation 2. Discount')
    event_milage_addable = models.CharField(
        max_length=1, db_comment='When accumulating points for each product, Y. Accumulated N. Not accumulated')
    event_milage_addable2 = models.CharField(
        max_length=1, db_comment='When product-specific points are discounted, Y. Accumulated N. Not accumulated')
    event_ptype = models.CharField(max_length=1, db_comment='Payment method 0. All payments 2. Cash payment only')
    event_per = models.FloatField(blank=True, null=True, db_comment='discount rate')
    event_round = models.CharField(max_length=10, db_comment='truncation unit')
    reg_date = models.IntegerField(db_comment='Event registration date')

    class Meta:
        db_table = 'wm_event'
