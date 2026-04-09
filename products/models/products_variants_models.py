from django.db import models


class ErpComplexOption(models.Model):
    complex_no = models.AutoField(primary_key=True)
    barcode = models.CharField(unique=True, max_length=30)
    sku = models.CharField(max_length=50)
    pno = models.IntegerField()
    qty = models.IntegerField()
    complex_option_name = models.CharField(max_length=250)
    opt1 = models.IntegerField()
    opt2 = models.IntegerField()
    auto_create_yn = models.CharField(max_length=1)
    base_stock_qty = models.IntegerField()
    safe_stock_qty = models.IntegerField()
    force_soldout = models.CharField(max_length=1)
    limit_qty = models.IntegerField()
    del_yn = models.CharField(max_length=1)
    reg_user = models.CharField(max_length=50, blank=True, null=True)
    reg_date = models.DateTimeField(blank=True, null=True)
    upd_user = models.CharField(max_length=50, blank=True, null=True)
    upd_date = models.DateTimeField(blank=True, null=True)
    remote_ip = models.CharField(max_length=15, blank=True, null=True)
    opts = models.CharField(max_length=200)
    is_soldout = models.CharField(max_length=1)
    color_cd = models.CharField(max_length=20, blank=True, null=True)
    size_cd = models.CharField(max_length=20, blank=True, null=True)
    ori_no = models.IntegerField()

    class Meta:
        db_table = 'erp_complex_option'
