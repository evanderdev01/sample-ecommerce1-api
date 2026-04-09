from django.db import models


class Category(models.Model):
    no = models.AutoField(primary_key=True, db_comment='Unique number')
    name = models.CharField(max_length=100, db_comment='Classification name')
    code = models.CharField(max_length=30, blank=True, null=True)
    big = models.IntegerField(db_comment='Main category unique number')
    mid = models.IntegerField(db_comment='Middle classification unique number')
    small = models.IntegerField()
    level = models.CharField(max_length=1, db_comment='Classification level')
    prd_type = models.CharField(max_length=1)
    hidden = models.CharField(max_length=1, db_comment='Hidden or not (Y, N)')
    mobile_hidden = models.CharField(max_length=1, db_comment='Whether mobile is hidden (Y, N)')
    access_member = models.CharField(max_length=50, db_comment='Accessible member')
    cols = models.CharField(max_length=3)
    rows = models.CharField(max_length=3)
    cut_title = models.IntegerField()
    template = models.CharField(max_length=50)
    use_top = models.CharField(max_length=1)
    top_prd = models.TextField(blank=True, null=True)
    ctype = models.IntegerField(db_comment='Category Type')
    total_item = models.IntegerField()
    sort = models.IntegerField(db_comment='Sort order')
    add_cont1 = models.TextField()
    no_access_page = models.CharField(max_length=255, db_comment='Inaccessible customer redirect page')
    no_access_msg = models.CharField(max_length=255, db_comment='Output message when access is blocked')
    no_buy_msg = models.CharField(max_length=255)
    private = models.CharField(max_length=1, db_comment='Whether there is a personal payment window (Y, N)')
    updir = models.CharField(max_length=50)
    upfile1 = models.CharField(max_length=100)
    reg_date = models.DateTimeField()

    class Meta:
        db_table = 'wm_category'
        db_table_comment = 'Product classification'
