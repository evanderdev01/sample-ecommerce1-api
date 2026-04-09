from django.db import models


class ProductFiled(models.Model):
    no = models.AutoField(primary_key=True, db_comment='Unique number')
    pno = models.IntegerField(db_comment='Product identification number')
    fno = models.IntegerField(db_comment='Item unique number')
    value = models.CharField(max_length=500, db_comment='item value')
    ori_no = models.IntegerField()

    class Meta:
        db_table = 'wm_product_filed'
        db_table_comment = 'Items by product'


class ProductFiledSet(models.Model):
    no = models.AutoField(primary_key=True, db_comment='Unique number')
    category = models.IntegerField(db_comment='Information notice group code')
    ftype = models.CharField(max_length=1, db_comment='Item type (1: direct input type, 2: selection type)')
    name = models.CharField(max_length=100, db_comment='Item name')
    soptions = models.CharField(max_length=255, blank=True, null=True, db_comment='Optional')
    updir = models.CharField(max_length=255, blank=True, null=True, db_comment='image path')
    upfile1 = models.CharField(max_length=40, blank=True, null=True, db_comment='image')
    ori_upfile1 = models.CharField(max_length=255, blank=True, null=True)
    sort = models.IntegerField(db_comment='Sort')
    default_value = models.TextField()

    class Meta:
        db_table = 'wm_product_filed_set'
        db_table_comment = 'Product item'
