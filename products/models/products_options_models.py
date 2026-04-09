from django.db import models


class ProductOptionSet(models.Model):
    no = models.AutoField(primary_key=True, db_comment='Unique number')
    name = models.CharField(max_length=50, db_comment='Option name')
    necessary = models.CharField(max_length=1)
    otype = models.CharField(max_length=2)
    how_cal = models.CharField(max_length=1)
    deco_use = models.CharField(max_length=1, db_comment='Whether to display additional amount (Y, N)')
    deco1 = models.CharField(max_length=30, blank=True, null=True, db_comment='Before displaying additional amount')
    deco2 = models.CharField(max_length=30, blank=True, null=True,  db_comment='After displaying the additional amount')
    unit = models.CharField(max_length=15, blank=True, null=True, db_comment='Unit')
    items = models.TextField(blank=True, null=True, db_comment='Optional items')
    pno = models.IntegerField(blank=True, null=True, db_comment='Product identification number')
    stat = models.CharField(max_length=1, db_comment='situation')
    reg_date = models.IntegerField(db_comment='Registration date')
    sort = models.FloatField(db_comment='Sort')
    ea_ck = models.CharField(max_length=1, blank=True, null=True,
                             db_comment='Whether the product quantity is linked to limited stock (Y, N)')
    items_ea = models.TextField(blank=True, null=True)
    out_hide = models.CharField(max_length=1, blank=True, null=True)
    updir = models.CharField(max_length=50, db_comment='Option Name Image Path')
    upfile1 = models.CharField(max_length=100, db_comment='Option Name Image')
    desc = models.TextField()
    partner_no = models.IntegerField()
    ori_no = models.IntegerField()

    class Meta:
        db_table = 'wm_product_option_set'
        db_table_comment = 'Product options'


class ProductOptionItem(models.Model):
    no = models.AutoField(primary_key=True)
    pno = models.IntegerField()
    opno = models.IntegerField()
    iname = models.CharField(max_length=30)
    add_price = models.FloatField(db_comment='Additional product amount per option')
    ea = models.IntegerField(db_comment='Quantity for limited use')
    max_val = models.IntegerField()
    min_val = models.IntegerField()
    add_price_option = models.IntegerField()
    min_area = models.IntegerField()
    min_area_option = models.CharField(max_length=1)
    sort = models.IntegerField()
    reg_date = models.IntegerField()
    hidden = models.CharField(max_length=1)
    ds_opt = models.CharField(max_length=20, blank=True, null=True)
    chip_idx = models.IntegerField(db_comment='Color chip idx')
    complex_no = models.IntegerField()
    ori_no = models.IntegerField()

    class Meta:
        db_table = 'wm_product_option_item'


class ProductOptionColorchip(models.Model):
    no = models.AutoField(primary_key=True)
    type = models.CharField(max_length=4)
    name = models.CharField(max_length=50)
    updir = models.CharField(max_length=50)
    upfile1 = models.CharField(max_length=50)
    code = models.CharField(max_length=7)
    w1 = models.IntegerField()
    h1 = models.IntegerField()
    reg_date = models.IntegerField()

    class Meta:
        db_table = 'wm_product_option_colorchip'


class ProductOptionImg(models.Model):
    no = models.AutoField(primary_key=True)
    pno = models.IntegerField()
    opno = models.IntegerField()
    idx = models.IntegerField()
    updir = models.CharField(max_length=64)
    upfile1 = models.CharField(max_length=64)
    upfile2 = models.CharField(max_length=64)
    w1 = models.IntegerField()
    w2 = models.IntegerField()
    h1 = models.IntegerField()
    h2 = models.IntegerField()
    size2 = models.IntegerField()
    size1 = models.IntegerField()
    reg_date = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'wm_product_option_img'
