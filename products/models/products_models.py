from django.db import models
from django.utils import timezone
from django.db.models import Q


class ProductManager(models.Manager):
    def get_queryset(self):
        not_stat = ~Q(stat=1, del_stat=1)
        return super().get_queryset().filter(not_stat)


class Product(models.Model):
    no = models.AutoField(primary_key=True, db_comment='Unique number')
    hash = models.CharField(unique=True, max_length=32, db_comment='System code')
    code = models.CharField(max_length=30, db_comment='Product Code')
    prd_type = models.CharField(max_length=1)
    name = models.CharField(max_length=200, db_comment='Product name')
    seller = models.CharField(max_length=100, db_comment='Purchaser')
    seller_idx = models.IntegerField(db_comment='Purchaser code')
    origin_name = models.CharField(max_length=255, db_comment='Company name')
    stat = models.IntegerField(db_comment='Product status')
    sell_prc = models.FloatField()
    sell_prc9 = models.FloatField()
    set_rate = models.CharField(max_length=500, db_comment='Select Discount Rate')
    qty_rate = models.CharField(max_length=200)
    m_sell_prc = models.FloatField()
    weight = models.FloatField()
    normal_prc = models.FloatField()
    m_normal_prc = models.FloatField()
    milage = models.FloatField()
    origin_prc = models.FloatField()
    set_sale_prc = models.FloatField(db_comment='Set discount')
    set_sale_type = models.CharField(max_length=1, db_comment='Set discount basis p. percent m. amount')
    set_each = models.CharField(max_length=1, db_comment='Set sub-products cannot be sold individually')
    ea_type = models.CharField(max_length=1, db_comment='Quantity type (1: Wing POS, 2: Unlimited, 3: Limited)')
    ea = models.IntegerField(db_comment='Quantity')
    stock_yn = models.CharField(max_length=1)
    min_ord = models.CharField(max_length=5, db_comment='Minimum order limit')
    max_ord = models.CharField(max_length=5, db_comment='Maximum order limit')
    max_ord_mem = models.IntegerField(db_comment='Maximum order limit per member')
    updir = models.CharField(max_length=25, blank=True, null=True, db_comment='Image path')
    upfile1 = models.CharField(max_length=40, blank=True, null=True, db_comment='Enlarge image')
    upfile2 = models.CharField(max_length=40, blank=True, null=True, db_comment='Detailed basic image')
    upfile3 = models.CharField(max_length=40, blank=True, null=True, db_comment='Product list image')
    upfile4 = models.CharField(max_length=40, db_comment='Additional image $index')
    upfile5 = models.CharField(max_length=40, db_comment='Additional image $index')
    w1 = models.PositiveIntegerField(blank=True, null=True, db_comment='View enlarged image width')
    w2 = models.PositiveIntegerField(blank=True, null=True, db_comment='Detailed basic image width')
    w3 = models.PositiveIntegerField(blank=True, null=True, db_comment='Product list image width')
    w4 = models.IntegerField(db_comment='Additional image $index horizontal')
    w5 = models.IntegerField(db_comment='Additional image $index horizontal')
    h1 = models.PositiveIntegerField(blank=True, null=True, db_comment='View enlarged image height')
    h2 = models.PositiveIntegerField(blank=True, null=True, db_comment='Detailed basic image height')
    h3 = models.PositiveIntegerField(blank=True, null=True, db_comment='Product list image height')
    h4 = models.IntegerField(db_comment='Additional image $index vertical')
    h5 = models.IntegerField(db_comment='Additional image $index vertical')
    content1 = models.TextField(db_comment='Summary explanation')
    content2 = models.TextField(db_comment='Detailed product description')
    content3 = models.TextField(db_comment='Common information 1')
    content4 = models.TextField(db_comment='Common information 2')
    content5 = models.TextField(db_comment='Common information 3')
    fieldset = models.IntegerField(db_comment='Field set used (product notice) number')
    icons = models.CharField(max_length=100, db_comment='Icon unique number')
    ref_prd = models.CharField(max_length=100, db_comment='Related product unique number')
    reg_date = models.IntegerField(db_comment='Registration date')
    edt_date = models.IntegerField(db_comment='Modification date')
    rev_cnt = models.IntegerField(db_comment='Number of product reviews')
    rev_avg = models.FloatField(db_comment='Average product review score')
    rev_total = models.IntegerField()
    top_prd = models.CharField(max_length=30)
    qna_cnt = models.PositiveIntegerField(db_comment='Number of product Q&As')
    hit_view = models.PositiveIntegerField(db_comment='Views')
    hit_order = models.PositiveIntegerField(db_comment='Number of orders')
    hit_sales = models.PositiveIntegerField(db_comment='Number of sales')
    hit_search = models.PositiveIntegerField()
    hit_cart = models.PositiveIntegerField(db_comment='Add to Cart')
    hit_wish = models.PositiveIntegerField(db_comment='Number of products of interest')
    event_sale = models.CharField(max_length=1)
    etc1 = models.CharField(max_length=255)
    etc2 = models.CharField(max_length=255)
    keyword = models.CharField(max_length=255, db_comment='Search keyword')
    checkout = models.CharField(max_length=1, db_comment='Checkout product status (Y, N)')
    smartstore = models.CharField(max_length=1)
    use_talkpay = models.CharField(max_length=1)
    use_talkstore = models.CharField(max_length=1, db_comment='Whether to use Kakao Pay for purchases')
    show_mobile = models.CharField(max_length=1)
    member_sale = models.CharField(max_length=1)
    coupon = models.CharField(max_length=255)
    free_delivery = models.CharField(max_length=1)
    oversea_free_delivery = models.CharField(max_length=1, db_comment='Free overseas shipping')
    dlv_alone = models.CharField(max_length=1, db_comment='Individual delivery')
    tax_free = models.CharField(max_length=1)
    no_ep = models.CharField(max_length=1)
    no_milage = models.CharField(max_length=1, db_comment='Points cannot be used')
    no_cpn = models.CharField(max_length=1, db_comment='Coupon cannot be used')
    gift_use = models.CharField(max_length=1)
    mng_memo = models.TextField()
    wm_sc = models.IntegerField()
    sortbig = models.IntegerField(db_comment='Main category sort order')
    sortmid = models.IntegerField(db_comment='Middle classification sort order')
    sortsmall = models.IntegerField(db_comment='Subcategory sort order')
    sortdepth4 = models.IntegerField(db_comment='Subcategory sort order')
    ep_stat = models.CharField(max_length=255)
    edt_date2 = models.IntegerField()
    hs_code = models.CharField(max_length=15, db_comment='HS Code')
    name_referer = models.CharField(max_length=200, db_comment='Product name for reference only')
    del_stat = models.IntegerField(db_comment='Status before deletion')
    del_date = models.IntegerField(db_comment='Recycle bin addition date')
    del_admin = models.CharField(max_length=50, db_comment='Recycle Bin Disposal Manager')
    ts_use = models.CharField(max_length=1)
    ts_set = models.IntegerField()
    ts_dates = models.IntegerField()
    ts_datee = models.IntegerField()
    ts_names = models.CharField(max_length=200)
    ts_namee = models.CharField(max_length=200)
    ts_event_type = models.CharField(max_length=1)
    ts_saleprc = models.FloatField(blank=True, null=True, db_comment='Discount rate/amount at designated time')
    ts_saletype = models.CharField(max_length=10)
    ts_cut = models.IntegerField()
    ts_state = models.IntegerField()
    ts_ing = models.CharField(max_length=1)
    delivery_set = models.PositiveIntegerField(db_comment='Delivery policy set number for each product')
    nstoreid = models.BigIntegerField(db_column='nstoreId')  # Field name made lowercase.
    n_store_check = models.CharField(max_length=1, db_comment='Whether to use smart store')
    compare_today_start = models.CharField(max_length=1)
    import_flag = models.CharField(max_length=1)
    sell_prc_consultation = models.CharField(max_length=150, blank=True, null=True,
                                             db_comment='Alternative sales phrase')
    sell_prc_consultation_msg = models.CharField(max_length=300, blank=True, null=True,
                                                 db_comment='Message when ordering alternative sales price phrases')
    m_content = models.TextField()
    use_m_content = models.CharField(max_length=1)
    partner_no = models.IntegerField(db_comment='Partner code')
    partner_stat = models.CharField(max_length=1, db_comment='1. Wait 2. Approval 3. Reject')
    partner_rate = models.FloatField(db_comment='Store product fee')
    ori_no = models.IntegerField()
    dlv_type = models.CharField(max_length=1, db_comment='0.General 1.Direct delivery from head office')
    perm_lst = models.CharField(max_length=1, db_comment='Product list exposure')
    perm_dtl = models.CharField(max_length=1, db_comment='Whether or not product details are exposed')
    perm_sch = models.CharField(max_length=1, db_comment='Product search exposure')
    storage_no = models.IntegerField()
    colorchip_cache = models.CharField(max_length=500)

    objects = ProductManager()

    def delete(self, using=None, keep_parents=False):
        self.stat = 1
        self.del_stat = 1
        self.del_date = timezone.now().timestamp()
        self.save()

    def restore(self):
        self.stat = 2
        self.del_stat = 0
        self.del_date = 0
        self.save()

    class Meta:
        db_table = 'wm_product'


class ProductIcon(models.Model):
    no = models.SmallAutoField(primary_key=True, db_comment='Unique number')
    upfile = models.CharField(max_length=36, db_comment='Image')
    reg_date = models.IntegerField(db_comment='Registration date')
    itype = models.CharField(max_length=1, db_comment='Automatic icon type (1: interest-free installment, 2: event, '
                                                      '3: coupon, 4: sold out, 5: free shipping, 6: set discount)')
    ori_no = models.IntegerField()
    sort = models.IntegerField()

    class Meta:
        db_table = 'wm_product_icon'
        db_table_comment = 'Product icon'


class ProductLink(models.Model):
    # product link to categories model
    idx = models.AutoField(primary_key=True)
    ctype = models.CharField(max_length=1)
    nbig = models.IntegerField()
    nmid = models.IntegerField()
    nsmall = models.IntegerField()
    ndepth4 = models.IntegerField()
    pno = models.IntegerField()
    sort_big = models.IntegerField()
    sort_mid = models.IntegerField()
    sort_small = models.IntegerField()
    sort_depth4 = models.IntegerField()

    class Meta:
        db_table = 'wm_product_link'
        unique_together = (('pno', 'nbig', 'nmid', 'nsmall', 'ndepth4'),)


class ProductImage(models.Model):
    # This is an additional product image model
    no = models.AutoField(primary_key=True, db_comment='Unique number')
    pno = models.IntegerField(db_comment='Product identification number')
    filetype = models.CharField(max_length=1)
    updir = models.CharField(max_length=50, db_comment='Image path')
    filename = models.CharField(max_length=38, db_comment='File name')
    ofilename = models.CharField(max_length=100, db_comment='Existing file name')
    stat = models.CharField(max_length=1, db_comment='Status (1: Waiting, 2: Registered, 3: Out of stock, 4: Hidden)')
    reg_date = models.IntegerField(db_comment='Registration date')
    width = models.SmallIntegerField(db_comment='Image horizontal size')
    height = models.SmallIntegerField(db_comment='Image vertical size')
    filesize = models.IntegerField(db_comment='Image file size')
    sort = models.IntegerField(blank=True, null=True, db_comment='Sort order')
    ori_no = models.IntegerField()
    option_item_no = models.IntegerField()

    class Meta:
        db_table = 'wm_product_image'
        db_table_comment = 'Product image'


class ProductRefprd(models.Model):
    # Related product and set product
    # group = 1: Related product, group = 99: Set product

    no = models.AutoField(primary_key=True, db_comment='idx')
    pno = models.IntegerField(db_comment='Product number')
    group = models.IntegerField(db_comment='Group number')
    refpno = models.IntegerField(db_comment='Related product number')
    sort = models.IntegerField(db_comment='Sort order')
    reg_date = models.IntegerField(db_comment='Registration date and time')
    ori_no = models.IntegerField()

    class Meta:
        db_table = 'wm_product_refprd'
        unique_together = (('pno', 'group', 'refpno'),)


class ProductGift(models.Model):
    no = models.AutoField(primary_key=True, db_comment='Unique Number')
    name = models.CharField(max_length=150, db_comment='Gift Name')
    updir = models.CharField(max_length=20, db_comment='Image Path')
    upfile = models.CharField(max_length=36, db_comment='Image')
    content = models.TextField(db_comment='Description')
    reg_date = models.IntegerField(db_comment='Registration Date')
    price_limit = models.FloatField(db_comment='Gift Conditions')
    price_max = models.FloatField(db_comment='Gift Conditions')
    use = models.CharField(max_length=1, db_comment='Use (Y, N)')
    delete = models.CharField(max_length=1)
    point_limit = models.IntegerField(db_comment='Purchase Points')
    order_gift_member = models.CharField(max_length=1, blank=True, null=True)
    order_gift_first = models.CharField(max_length=1, blank=True, null=True)
    complex_no = models.IntegerField()
    sdate = models.IntegerField()
    edate = models.IntegerField()
    attach_type = models.CharField(max_length=1, blank=True, null=True)
    attach_items = models.TextField(blank=True, null=True)
    partner_type = models.CharField(max_length=1, blank=True, null=True)
    partner_no = models.IntegerField()

    class Meta:
        db_table = 'wm_product_gift'
        db_table_comment = 'Gift'


class WmConfig(models.Model):
    name = models.CharField(primary_key=True, max_length=50)
    value = models.CharField(max_length=300, blank=True, null=True)
    reg_date = models.IntegerField(blank=True, null=True)
    edt_date = models.IntegerField(blank=True, null=True)
    admin_id = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        db_table = 'wm_config'
