from django.db import models


class DeliveryArea(models.Model):
    no = models.AutoField(primary_key=True, db_comment='Unique number')
    area = models.TextField(db_comment='Area name')
    price = models.IntegerField(db_comment='Additional shipping amount')
    partner_no = models.CharField(max_length=20)

    class Meta:
        db_table = 'wm_delivery_area'
        db_table_comment = 'Additional shipping cost by region (simple)'


class DeliveryAreaDetail(models.Model):
    no = models.AutoField(primary_key=True, db_comment='Unique number')
    name = models.CharField(max_length=50, db_comment='Area name')
    sido = models.CharField(max_length=20, db_comment='Province')
    gugun = models.CharField(max_length=20, db_comment='County/District')
    dong = models.TextField(db_comment='Neighborhood/District')
    ri = models.TextField(blank=True, null=True)
    addprc = models.IntegerField(db_comment='Additional shipping amount')
    reg_date = models.IntegerField(db_comment='Registration date (Timestamp)')
    sort = models.IntegerField(db_comment='Sort order')
    partner_no = models.IntegerField()

    class Meta:
        db_table = 'wm_delivery_area_detail'
        db_table_comment = 'Additional shipping cost details by region'


class DeliveryRange(models.Model):
    no = models.AutoField(primary_key=True)
    type = models.CharField(max_length=1, db_comment='D: Non-delivery area, A: Delivery available area')
    name = models.CharField(max_length=50, db_comment='Delivery address alias')
    sido = models.CharField(max_length=20, db_comment='Province')
    gugun = models.CharField(max_length=20, db_comment='County/District')
    dong = models.TextField(db_comment='Neighborhood/District')
    ri = models.TextField(db_comment='Rural settlement/Village')
    reason = models.TextField(db_comment='Reason for non-delivery')
    reg_date = models.DateTimeField(db_comment='Registration date and time')
    partner_no = models.IntegerField(db_comment='Store code')

    class Meta:
        db_table = 'wm_delivery_range'


class DeliveryUrl(models.Model):
    no = models.AutoField(primary_key=True, db_comment='Unique number')
    name = models.CharField(max_length=30, db_comment='Delivery company name')
    url = models.CharField(max_length=150, db_comment='Cargo tracking URL')
    sort = models.IntegerField(db_comment='Sort order')
    transfer_price = models.CharField(
        max_length=1, blank=True, null=True, db_comment='Conversion for overseas shipping')
    overseas_delivery = models.CharField(max_length=1, blank=True, null=True, db_comment='Domestic/overseas delivery')
    partner_no = models.IntegerField()
    sweettracker = models.CharField(max_length=2)
    tax_use = models.CharField(max_length=1, blank=True, null=True)

    class Meta:
        db_table = 'wm_delivery_url'
        db_table_comment = 'Delivery company information'


class OsDeliveryArea(models.Model):
    no = models.AutoField(primary_key=True)
    delivery_com = models.IntegerField(db_comment='Delivery company no')
    name = models.CharField(max_length=50, db_comment='Area name')
    order = models.IntegerField(blank=True, null=True, db_comment='Output order')
    oversea_dlv_free = models.CharField(max_length=1, blank=True, null=True)
    oversea_dlv_free_limit = models.FloatField(blank=True, null=True)

    class Meta:
        db_table = 'wm_os_delivery_area'
        db_table_comment = 'International delivery region settings'


class OsDeliveryCountry(models.Model):
    no = models.AutoField(primary_key=True)
    delivery_com = models.IntegerField(db_comment='Delivery company no')
    area_no = models.IntegerField(db_comment='Delivery area no')
    country_code = models.CharField(max_length=5, blank=True, null=True, db_comment='country code')

    class Meta:
        db_table = 'wm_os_delivery_country'
        db_table_comment = 'Countries by delivery area'


class OsDeliveryPrc(models.Model):
    no = models.AutoField(primary_key=True)
    delivery_com = models.IntegerField(db_comment='Delivery company no')
    area_no = models.IntegerField(db_comment='Region no')
    weight = models.FloatField(blank=True, null=True, db_comment='Weight (kg)')
    price = models.FloatField(blank=True, null=True, db_comment='Amount')
    order = models.IntegerField(blank=True, null=True)

    class Meta:
        db_table = 'wm_os_delivery_prc'
        db_table_comment = 'Overseas shipping cost by weight'


class PartnerDelivery(models.Model):
    no = models.AutoField(primary_key=True)
    partner_no = models.IntegerField(db_comment='Store partner code')
    delivery_type = models.CharField(max_length=1, db_comment='1. Free 2. Cash on delivery 3. By amount')
    dlv_fee2 = models.FloatField(db_comment='Cash on delivery fee')
    dlv_fee3 = models.FloatField()
    delivery_base = models.CharField(max_length=1, db_comment='1. Order amount 2. Payment amount')
    delivery_free_limit = models.FloatField(db_comment='Free shipping standard amount')
    delivery_fee = models.FloatField(db_comment='Delivery fee')
    delivery_free_milage = models.CharField(max_length=1, db_comment='Payment Amount Points Policy')
    delivery_prd_free = models.CharField(max_length=1, db_comment='Whether to use free shipping product')
    delivery_prd_free2 = models.CharField(max_length=1,
                                          db_comment='Whether to use fixed delivery or free delivery product')
    free_delivery_area = models.CharField(max_length=1,
                                          db_comment='In case of free delivery, is there a shipping fee by region?')
    partner_adddlv_type = models.CharField(max_length=1)

    class Meta:
        db_table = 'wm_partner_delivery'


class ProductDeliverySet(models.Model):
    no = models.AutoField(primary_key=True)
    partner_no = models.IntegerField(db_comment='Partner Code')
    set_name = models.CharField(max_length=100, db_comment='Set name')
    delivery_type = models.CharField(max_length=1,
                                     db_comment='3. Delivery by amount 4. Delivery by quantity 5. Fixed delivery')
    delivery_base = models.CharField(max_length=1, db_comment='1. Based on order amount 2. Based on payment amount')
    delivery_loop_type = models.CharField(max_length=1, db_comment='Use repeating price patterns')
    delivery_free_limit = models.TextField(db_comment='Delivery fee')
    free_delivery_area = models.CharField(
        max_length=1, db_comment='Delivery fee between islands Y. Charged even when delivery is free, '
                                 'N. Not charged even when delivery is free, X. Not charged unconditionally')
    free_yn = models.CharField(
        max_length=1, db_comment='During free shipping events and free shipping for members, individual shipping '
                                 'costs are free.')
    edt_date = models.DateTimeField()
    reg_date = models.DateTimeField()
    admin_id = models.CharField(max_length=50, db_comment='Registration Manager')

    class Meta:
        db_table = 'wm_product_delivery_set'


