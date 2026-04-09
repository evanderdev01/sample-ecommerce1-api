import pytz
from django.utils import timezone
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from orders.models.orders_models import OrderProduct, Order
from products.models.products_variants_models import ErpComplexOption
from products.models.products_options_models import ProductOptionSet, ProductOptionItem

from orders.utils.constant import (
    CONST_BASE_ORDER_STATUS_REVERSE, CONST_MAPPING_REQUEST_UNDONE, CONST_MAPPING_STATUS_CODE_ORDER_ITEMS,
    CONST_MAPPING_CLAIM_REASON_TYPE_WM_CS_CANCEL, CONST_MAPPING_CLAIM_REASON_TYPE_WM_CS_RETURN_EXCHANGE,
    CONST_MAPPING_CLAIM_REASON_TYPE, CONST_CANCEL_CLAIM_STATUS, CONST_RETURN_CLAIM_STATUS, CONST_EXCHANGE_CLAIM_STATUS,
)
from utils.base_serializer import BaseModelSerializer, CustomFloatField, BaseSerializer, UnixTimestampField


class OrderItemSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(read_only=True, default=1, help_text="Shop number")
    item_no = serializers.IntegerField(source='no', read_only=True, help_text="Item number")
    order_item_code = serializers.SerializerMethodField(help_text="Order item code")
    variant_code = serializers.SerializerMethodField(help_text="""Variant code

System assigned code to variant. This code cannot be duplicated.""")
    product_no = serializers.IntegerField(source="pno", help_text="Product number")
    product_code = serializers.SerializerMethodField(help_text="Product code")
    internal_product_name = serializers.SerializerMethodField(help_text="Product name (Admin)")
    custom_product_code = serializers.SerializerMethodField(help_text="Custom product code")
    custom_variant_code = serializers.SerializerMethodField(help_text="Custom variant code")
    eng_product_name = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Product name (English)")

    option_id = serializers.IntegerField(  # checking ...
        read_only=True, default=None, help_text="Option ID")
    option_value = serializers.CharField(  # checking ...
        read_only=True, default="", help_text="Option value")

    option_value_default = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Option value (default)")

    additional_option_value = serializers.CharField(  # checking ...
        read_only=True, default="", help_text="Additional option value")
    additional_option_values = serializers.SerializerMethodField(  # checking ...
        default=[], help_text="Additional option values")

    product_name = serializers.CharField(source="name", help_text="Product name")
    product_name_default = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Product name (default)")

    product_price = CustomFloatField(inp_field='product_price', source="sell_prc", help_text="Product price")
    option_price = CustomFloatField(inp_field='option_price', source='option_prc', help_text="Option price")
    additional_discount_price = serializers.SerializerMethodField(help_text="Additional discount price")
    coupon_discount_price = serializers.SerializerMethodField(help_text="Coupon discount price")
    app_item_discount_amount = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    payment_amount = CustomFloatField(inp_field='payment_amount', source="total_prc", help_text="Payment amount")
    quantity = serializers.IntegerField(source="buy_ea", help_text="Quantity")
    product_tax_type = serializers.SerializerMethodField(help_text="""Tax classify by products

A: Taxable
B: Tax-free C: Nontaxable""")
    tax_rate = serializers.IntegerField(  # Not implemented
        read_only=True, default=None, help_text="Tax rate")
    supplier_product_name = serializers.SerializerMethodField(help_text="Supplier product name")
    supplier_transaction_type = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Supplier transaction type")
    supplier_id = serializers.SerializerMethodField(help_text="Supplier ID")
    supplier_name = serializers.SerializerMethodField(help_text="Supplier name")
    tracking_no = serializers.CharField(source='dlv_code', help_text="Tracking number")
    shipping_code = serializers.CharField(  # checking ...
        read_only=True, default="", help_text="Shipping code")
    claim_code = serializers.SerializerMethodField(help_text="Claim code")
    claim_reason_type = serializers.SerializerMethodField(help_text="Claim reason type")
    claim_reason = serializers.SerializerMethodField(help_text="Claim reason")

    refund_bank_name = serializers.SerializerMethodField(help_text="Refund bank name")
    refund_bank_account_no = serializers.SerializerMethodField(help_text="Refund bank account number")
    refund_bank_account_holder = serializers.SerializerMethodField(help_text="Refund bank account holder")

    post_express_flag = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="""Korea Post

Whether post express linked or not.""")
    order_status = serializers.SerializerMethodField(source='status', help_text="Order status")
    request_undone = serializers.SerializerMethodField(help_text="Request undone")
    order_status_additional_info = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Order status additional info")
    claim_quantity = serializers.IntegerField(source='buy_ea', help_text="Claim quantity")
    status_code = serializers.SerializerMethodField(help_text="Status code")

    status_text = serializers.CharField(source='status', help_text="Status text")
    open_market_status = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Open market status")
    shipping_company_id = serializers.IntegerField(source="dlv_no", help_text="Shipping company ID")
    shipping_company_name = serializers.SerializerMethodField(help_text="Shipping company name")
    shipping_company_code = serializers.SerializerMethodField(help_text="Shipping company code")
    naver_pay_order_id = serializers.CharField(source='smartstore_ono', help_text="Naver pay order ID")
    naver_pay_claim_status = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Naver Pay claim status")
    individual_shipping_fee = CustomFloatField(
        inp_field='individual_shipping_fee', source='prd_dlv_prc', help_text="Individual shipping fee")

    shipping_fee_type = serializers.SerializerMethodField(help_text="Shipping fee type")
    shipping_fee_type_text = serializers.SerializerMethodField(help_text="Shipping fee type text")

    shipping_payment_option = serializers.CharField(  # checking
        read_only=True, default=None, help_text="Shipping payment option")

    payment_info_id = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Payment info ID")
    original_item_no = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Original item number")
    store_pickup = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Store pickup option")

    ordered_date = serializers.DateTimeField(source="date1", format="%Y-%m-%dT%H:%M:%S%z",
                                             read_only=True, default=None, help_text="Ordered date")
    shipped_date = serializers.DateTimeField(
        source="date4", read_only=True, format="%Y-%m-%dT%H:%M:%S%z", default=None, help_text="""Shipped date
    
Date of shipping started.""")
    delivered_date = serializers.DateTimeField(
        source="date5", read_only=True, format="%Y-%m-%dT%H:%M:%S%z", default=None, help_text="""Delivered date
        
Date of shipping end""")
    cancel_date = UnixTimestampField(source="repay_date", help_text="Cancel date")
    return_confirmed_date = serializers.SerializerMethodField(help_text="Return confirmed date")
    return_request_date = serializers.SerializerMethodField(help_text="Return request date")
    return_collected_date = serializers.SerializerMethodField(help_text="Return collected date")
    cancel_request_date = serializers.SerializerMethodField(help_text="Cancel request date")
    refund_date = UnixTimestampField(source="repay_date",  help_text="Refund date")
    exchange_request_date = serializers.SerializerMethodField(help_text="Exchange request date")
    exchange_date = serializers.SerializerMethodField(help_text="Exchange date")

    product_material = serializers.SerializerMethodField(help_text="Product material")

    product_material_eng = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Product material (English)")
    cloth_fabric = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Cloth fabric")

    product_weight = serializers.SerializerMethodField(help_text="Product weight")

    volume_size = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Volume size")
    volume_size_weight = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Volume size weight")
    clearance_category = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Clearance category")
    clearance_category_info = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Clearance category info")
    clearance_category_code = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Clearance category code")

    hs_code = serializers.SerializerMethodField(help_text="HS code")
    one_plus_n_event = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="1+N event")
    origin_place = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Origin place")
    origin_place_no = serializers.CharField(  # checking ...
        read_only=True, default=None, help_text="Origin place number")
    made_in_code = serializers.SerializerMethodField(help_text="Made in code")
    origin_place_value = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Origin place value")
    gift = serializers.SerializerMethodField(help_text="Gift")
    item_granting_gift = serializers.SerializerMethodField(help_text="Item granting gift")
    subscription = serializers.CharField(  # Not implemented
        read_only=True, default="F", help_text="Subscription")
    market_cancel_request = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Market cancel request")
    market_cancel_request_quantity = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Market cancel request quantity")
    market_fail_reason = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Market fail reason")
    market_fail_reason_guide = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Market fail reason guide")
    market_item_no = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Market item number")
    market_custom_variant_code = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Market custom variant code")
    option_type = serializers.CharField(  # Not implemented
        read_only=True, default="E", help_text="Option type")

    options = serializers.SerializerMethodField(help_text="Options")

    market_discount_amount = serializers.CharField(  # Not implemented
        read_only=True, default="0.00", help_text="Market discount amount")
    order_status_before_cs = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Order status before CS")

    @extend_schema_field({'type': 'string', 'example': None})
    def get_variant_code(self, obj):
        if obj.complex_no != 0:  # complex_no exists
            try:
                erp_option = ErpComplexOption.objects.get(complex_no=obj.complex_no)
                return erp_option.barcode
            except ErpComplexOption.DoesNotExist:
                return None
        else:  # complex_no does not exist
            if obj.option_idx:  # option_idx exists
                split_small = '<split_small>'
                split_big = '<split_big>'
                option_parts = obj.option_idx.split(split_big)
                option_numbers = []
                for part in option_parts:
                    if split_small in part:
                        option_number = part.split(split_small)[1]
                        option_numbers.append(option_number)
                
                # Constructing the variant code
                variant_code = [str(obj.pno)] + option_numbers

                return '-'.join(variant_code)
            else:  # option_idx does not exist
                return None
            
    @extend_schema_field({'type': 'string'})
    def get_internal_product_name(self, obj):
        return self.context['products_mapping'].get(obj.pno, {}).get('name_referer', None)

    @extend_schema_field({'type': 'string'})
    def get_product_code(self, obj):
        return self.context['products_mapping'].get(obj.pno, {}).get('code', None)

    @extend_schema_field({'type': 'string'})
    def get_custom_product_code(self, obj):
        return self.context['products_mapping'].get(obj.pno, {}).get('code', None)

    @extend_schema_field({'type': 'string', 'example': None})
    def get_custom_variant_code(self, obj):
        if obj.complex_no != 0:
            try:
                erp_option = ErpComplexOption.objects.get(complex_no=obj.complex_no)
                return erp_option.sku
            except ErpComplexOption.DoesNotExist:
                return None
        else:
            return None

    @extend_schema_field({'type': 'string', 'example': '0.00'})
    def get_additional_discount_price(self, obj):
        additional_discount_price = obj.sale1 + obj.sale2 + obj.sale3 + obj.sale4 + obj.sale6 + obj.sale8 + obj.sale9
        return f"{additional_discount_price:.2f}"

    @extend_schema_field({'type': 'string', 'example': '0.00'})
    def get_coupon_discount_price(self, obj):
        coupon_discount_price = obj.sale5 + obj.sale7
        return f"{coupon_discount_price:.2f}"

    @extend_schema_field({'type': 'string'})
    def get_order_status(self, obj):
        return CONST_BASE_ORDER_STATUS_REVERSE.get(obj.status, None)

    @extend_schema_field({'type': 'string'})
    def get_order_item_code(self, obj):
        return f"{obj.ono}-{obj.no}"

    @extend_schema_field({'type': 'string', 'format': 'binary', 'example': []})
    def get_additional_option_values(self, obj):
        return []

    @extend_schema_field({'type': 'string', 'example': 'A'})
    def get_product_tax_type(self, obj):
        return 'B' if self.context['products_mapping'].get(obj.pno, {}).get('tax_free', None) == 'Y' else 'A'

    @extend_schema_field({'type': 'string', 'example': None})
    def get_supplier_product_name(self, obj):
        return self.context['products_mapping'].get(obj.pno, {}).get('origin_name', None)

    @extend_schema_field({'type': 'integer', 'example': None})
    def get_supplier_id(self, obj):
        return self.context['products_mapping'].get(obj.pno, {}).get('seller_idx', None)

    @extend_schema_field({'type': 'string', 'example': None})
    def get_supplier_name(self, obj):
        return self.context['products_mapping'].get(obj.pno, {}).get('seller', None)

    @extend_schema_field({'type': 'string', 'format': 'date-time', 'example': None})
    def get_request_undone(self, obj):
        return CONST_MAPPING_REQUEST_UNDONE.get(obj.status, None)

    @extend_schema_field({'type': 'string', 'example': 'N1'})
    def get_status_code(self, obj):
        return CONST_MAPPING_STATUS_CODE_ORDER_ITEMS.get(obj.status, 'N1')

    @extend_schema_field({'type': 'string', 'example': '0.00'})
    def get_product_weight(self, obj):
        product_weight = self.context['products_mapping'].get(obj.pno, {}).get('weight', None)
        return f"{product_weight:.2f}" if product_weight else None

    @extend_schema_field({'type': 'string', 'example': None})
    def get_hs_code(self, obj):
        return self.context['products_mapping'].get(obj.pno, {}).get('hscode', None)

    @extend_schema_field({'type': 'string', 'example': None})
    def get_claim_code(self, obj):
        if obj.status in CONST_CANCEL_CLAIM_STATUS.keys():
            if obj.status in ('CANCEL_REQUEST', 'CANCEL_REJECT'):
                return f"C{obj.ono}"
            if obj.status == 'CANCEL_DONE':
                claim_code_suffix = self.context['order_payment_mapping'].get('no', '')
                if claim_code_suffix:
                    return f"C{obj.ono}-{claim_code_suffix}"
                return f"C{obj.ono}"
        if obj.status in CONST_RETURN_CLAIM_STATUS.keys():
            return f"R{obj.ono}"

        if obj.status in CONST_EXCHANGE_CLAIM_STATUS.keys():
            return f"E{obj.ono}"

    @extend_schema_field({'type': 'string', 'example': 'A'})
    def get_claim_reason_type(self, obj):
        cs_content = self.context['customer_consultation_mapping'].get('content', None)
        reason = self.context['order_payment_mapping'].get('reason', None)
        if 'CANCEL' in obj.claim_status:
            if cs_content:
                return CONST_MAPPING_CLAIM_REASON_TYPE_WM_CS_CANCEL.get('cs_content', 'I')

            else:
                return CONST_MAPPING_CLAIM_REASON_TYPE.get(reason, 'I')

        if 'RETURN' in obj.claim_status or 'EXCHANGE' in obj.claim_status:
            if cs_content:
                return CONST_MAPPING_CLAIM_REASON_TYPE_WM_CS_RETURN_EXCHANGE.get('cs_content', 'I')
            else:
                return CONST_MAPPING_CLAIM_REASON_TYPE.get(reason, 'I')
        return 'I'

    @extend_schema_field({'type': 'string', 'example': None})
    def get_claim_reason(self, obj):
        return self.context['customer_consultation_mapping'].get('content', None)

    @extend_schema_field({'type': 'string', 'example': None})
    def get_refund_bank_name(self, obj):
        return self.context['order_payment_mapping'].get('bank', None)

    @extend_schema_field({'type': 'string', 'example': None})
    def get_refund_bank_account_no(self, obj):
        return self.context['order_payment_mapping'].get('bank_account', None)

    @extend_schema_field({'type': 'string', 'example': None})
    def get_refund_bank_account_holder(self, obj):
        return self.context['order_payment_mapping'].get('bank_name', None)

    @extend_schema_field({'type': 'string', 'example': None})
    def get_shipping_company_name(self, obj):
        return self.context['delivery_mapping'].get(obj.dlv_no, None)

    @extend_schema_field({'type': 'string', 'example': None})
    def get_shipping_company_code(self, obj):
        return "{:04d}".format(obj.dlv_no) if obj.dlv_no else None

    @extend_schema_field({'type': 'string', 'example': 'T'})
    def get_shipping_fee_type(self, obj):
        if self.context['products_mapping'].get(obj.pno, {}).get('free_delivery', None) == 'Y':
            return 'T'

        delivery_set = self.context['products_mapping'].get(obj.pno, {}).get('delivery_set', None)

        _, delivery_type, delivery_loop_type = self.context['product_delivery_mapping'].get(
            delivery_set, (None, None, None))

        if delivery_type == 4 and delivery_loop_type == 'Y':
            return 'M'
        if delivery_type == 4 and delivery_loop_type == 'N':
            return 'D'
        if delivery_type == 5 and delivery_loop_type == 'Y':
            return 'N'
        if delivery_type == 5 and delivery_loop_type == 'N':
            return 'C'
        if delivery_type == 6:
            return 'R'
        return None
    
    @extend_schema_field({'type': 'string', 'example': "무료"})
    def get_shipping_fee_type_text(self, obj):
        shipping_fee_type = self.get_shipping_fee_type(obj)
        if shipping_fee_type == 'T':
            return '무료'
        elif shipping_fee_type == 'M':
            return '조건(금액)'
        elif shipping_fee_type == 'D':
            return '차등(금액)'
        elif shipping_fee_type == 'N':
            return '비례(수량)'
        elif shipping_fee_type == 'C':
            return '차등(수량)'
        elif shipping_fee_type == 'R':
            return '고정배송비'
        else:
            return '기본배송'

    @extend_schema_field({'type': 'string', 'example': '2021-01-01T00:20:28+0900'})
    def get_return_confirmed_date(self, obj):
        return_confirmed_date = self.context['order_product_log_mapping'].get(obj.no, {}).get(
            'latest_return_collecting', None)
        if not return_confirmed_date:
            return None
        return timezone.datetime.fromtimestamp(return_confirmed_date, tz=pytz.timezone('Asia/Seoul')).strftime(
            "%Y-%m-%dT%H:%M:%S%z")

    @extend_schema_field({'type': 'string', 'example': '2021-01-01T00:20:28+0900'})
    def get_return_request_date(self, obj):
        return_request_date = self.context['order_product_log_mapping'].get(obj.no, {}).get(
            'latest_return_request', None)
        if not return_request_date:
            return None

        return timezone.datetime.fromtimestamp(return_request_date, tz=pytz.timezone('Asia/Seoul')).strftime(
            "%Y-%m-%dT%H:%M:%S%z")

    @extend_schema_field({'type': 'string', 'example': '2021-01-01T00:20:28+0900'})
    def get_return_collected_date(self, obj):
        return_collected_date = self.context['order_product_log_mapping'].get(obj.no, {}).get(
            'latest_return_done', None)
        if not return_collected_date:
            return None
        return timezone.datetime.fromtimestamp(return_collected_date, tz=pytz.timezone('Asia/Seoul')).strftime(
            "%Y-%m-%dT%H:%M:%S%z")

    @extend_schema_field({'type': 'string', 'example': '2021-01-01T00:20:28+0900'})
    def get_cancel_request_date(self, obj):
        cancel_request_date = self.context['order_product_log_mapping'].get(obj.no, {}).get(
            'latest_cancel_request', None)
        if not cancel_request_date:
            return None
        return timezone.datetime.fromtimestamp(cancel_request_date, tz=pytz.timezone('Asia/Seoul')).strftime(
            "%Y-%m-%dT%H:%M:%S%z")

    @extend_schema_field({'type': 'string', 'example': '2021-01-01T00:20:28+0900'})
    def get_exchange_request_date(self, obj):
        exchange_request_date = self.context['order_product_log_mapping'].get(obj.no, {}).get(
            'latest_exchange_request', None)

        if not exchange_request_date:
            return None
        return timezone.datetime.fromtimestamp(exchange_request_date, tz=pytz.timezone('Asia/Seoul')).strftime(
            "%Y-%m-%dT%H:%M:%S%z")

    @extend_schema_field({'type': 'string', 'example': '2021-01-01T00:20:28+0900'})
    def get_exchange_date(self, obj):
        exchange_date = self.context['order_product_log_mapping'].get(obj.no, {}).get('latest_exchange_done', None)

        if not exchange_date:
            return None
        return timezone.datetime.fromtimestamp(exchange_date, tz=pytz.timezone('Asia/Seoul')).strftime(
            "%Y-%m-%dT%H:%M:%S%z")

    @extend_schema_field({'type': 'string', 'example': None})
    def get_product_material(self, obj):
        return self.context['product_filed_mapping'].get((obj.pno, 2), None)

    @extend_schema_field({'type': 'string', 'example': None})
    def get_made_in_code(self, obj):
        return self.context['product_filed_mapping'].get((obj.pno, 6), None)

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_gift(self, obj):
        return 'T' if obj.prd_type == "3" else 'F'

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_item_granting_gift(self, obj):
        if self.get_gift(obj) == 'T':
            return self.context['product_gifts_mapping'].get(obj.complex_no, None)
        return None

    @extend_schema_field({'type': 'array', 'items': {'type': 'object'}, 'example': []})
    def get_options(self, obj):
        if obj.complex_no != 0:  # complex_no exists
            try:
                erp_option = ErpComplexOption.objects.get(complex_no=obj.complex_no)
                opts = erp_option.opts
                if opts:
                    option_ids = opts.strip('_').split('_')
                    options = []
                    for index, option_id in enumerate(option_ids):
                        try:
                            option_item = ProductOptionItem.objects.get(no=int(option_id))
                            option_set = ProductOptionSet.objects.get(no=option_item.opno)
                            options.append({
                                "option_code": option_item.no,
                                "option_name": option_set.name,
                                "option_value": {
                                    "option_text": option_item.iname,
                                    "value_no": index + 1
                                }
                            })
                        except (ProductOptionItem.DoesNotExist, ProductOptionSet.DoesNotExist):
                            continue
                    return options if options else None
                else:
                    return None
            except ErpComplexOption.DoesNotExist:
                return None
        else:  # complex_no does not exist, use option_idx
            if obj.option_idx:  # option_idx exists
                split_small = '<split_small>'
                split_big = '<split_big>'
                
                option_parts = obj.option_idx.split(split_big)
                options = []
                
                for index, part in enumerate(option_parts):
                    try:
                        set_no, item_no = part.split(split_small)
                        option_set = ProductOptionSet.objects.get(no=int(set_no))
                        option_item = ProductOptionItem.objects.get(no=int(item_no))
                        options.append({
                            "option_code": option_item.no,
                            "option_name": option_set.name,
                            "option_value": {
                                "option_text": option_item.iname,
                                "value_no": index + 1
                            }
                        })
                    except (ProductOptionSet.DoesNotExist, ProductOptionItem.DoesNotExist, ValueError):
                        continue

                return options if options else None
            else:
                return None

    def __init__(self, *args, **kwargs):
        fields = kwargs.pop("fields", None)

        if fields:
            for item in dict(self.fields):
                if item not in fields:
                    self.fields.pop(item)

        super().__init__(*args, **kwargs)

    class Meta:
        model = OrderProduct
        fields = ["shop_no", "item_no", "order_item_code", "variant_code", "product_no", "product_code",
                  "internal_product_name", "custom_product_code", "custom_variant_code", "eng_product_name",
                  "option_id", "option_value", "option_value_default", "additional_option_value",
                  "additional_option_values", "product_name", "product_name_default", "product_price",
                  "option_price", "additional_discount_price", "coupon_discount_price", "app_item_discount_amount",
                  "payment_amount", "quantity", "product_tax_type", "tax_rate", "supplier_product_name",
                  "supplier_transaction_type", "supplier_id", "supplier_name", "tracking_no", "shipping_code",
                  "claim_code", "claim_reason_type", "claim_reason", "refund_bank_name", "refund_bank_account_no",
                  "refund_bank_account_holder", "post_express_flag", "order_status", "request_undone",
                  "order_status_additional_info", "claim_quantity", "status_code", "status_text", "open_market_status",
                  "shipping_company_id", "shipping_company_name", "shipping_company_code", "naver_pay_order_id",
                  "naver_pay_claim_status", "individual_shipping_fee", "shipping_fee_type", "shipping_fee_type_text",
                  "shipping_payment_option", "payment_info_id", "original_item_no", "store_pickup", "ordered_date",
                  "shipped_date", "delivered_date", "cancel_date", "return_confirmed_date", "return_request_date",
                  "return_collected_date", "cancel_request_date", "refund_date", "exchange_request_date",
                  "exchange_date", "product_material", "product_material_eng", "cloth_fabric", "product_weight",
                  "volume_size", "volume_size_weight", "clearance_category", "clearance_category_info",
                  "clearance_category_code", "hs_code", "one_plus_n_event", "origin_place", "origin_place_no",
                  "made_in_code", "origin_place_value", "gift", "item_granting_gift", "subscription",
                  "market_cancel_request", "market_cancel_request_quantity",
                  "market_fail_reason", "market_fail_reason_guide", "market_item_no", "market_custom_variant_code",
                  "option_type", "options", "market_discount_amount", "order_status_before_cs",
                  ]


class OrderItemsQueryParamsSerializer(BaseSerializer):
    fields = serializers.CharField(required=False, help_text='Use the "fields" parameter to view specific details')

    @staticmethod
    def validate_fields(fields):
        try:
            return [field.strip() for field in fields.split(',')]
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[fields] is invalid. (parameter.fields)')


class OrderItemCreateSerializer(BaseSerializer):
    product_no = serializers.CharField(required=True, help_text="Product number")
    quantity = serializers.IntegerField(required=True, help_text="Quantity")


class OrderItemUpdateSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(default=1, read_only=True, help_text="Shop number")
    order_id = serializers.CharField(read_only=True, source='ono', help_text="Order ID")
    order_item_code = serializers.SerializerMethodField()
    claim_type = serializers.CharField(write_only=True)
    claim_status = serializers.CharField(write_only=True, default='T')
    claim_reason_type = serializers.CharField(required=False, write_only=True, allow_null=True, default=None)
    claim_reason = serializers.CharField(required=False, write_only=True, allow_null=True, default=None)
    claim_quantity = serializers.IntegerField(required=False, write_only=True)
    # multi_invoice = CustomListSerializer(
    #     allow_null=True, inp_field='multi_invoice', child=CustomCharField(inp_field='multi_invoice'),
    #     help_text="Multi-shipping labels")
    multi_invoice = serializers.SerializerMethodField()

    @extend_schema_field({'type': 'string'})
    def get_order_item_code(self, obj):
        return f"{obj.ono}-{obj.no}"

    @extend_schema_field({'type': 'string', 'example': None})
    def get_multi_invoice(self, obj):
        return 'test'

    # @staticmethod
    # def validate_multi_invoice(multi_invoice):
    #     if multi_invoice is not None:
    #         raise serializers.ValidationError("Multi invoice cannot be set through this api, set default to null. "
    #                                           "(parameter.multi_invoice).")
    #
    #     return multi_invoice

    def validate_claim_quantity(self, claim_quantity):
        if claim_quantity != self.instance.buy_ea:
            raise serializers.ValidationError(
                f"Requested quantity is not matched with purchased quantity. (parameter.claim_quantity)")
        return claim_quantity

    @staticmethod
    def validate_claim_type(claim_type):
        if claim_type not in ['C', 'R']:
            raise serializers.ValidationError(
                f"[Claim_type] {claim_type} is invalid. Must be 'C' (취소) or 'R' (반품). (parameter.claim_type)")
        return claim_type

    @staticmethod
    def validate_claim_status(claim_status):
        if claim_status != 'T':
            raise serializers.ValidationError(
                f"[Claim_status] {claim_status} is invalid. Must be 'T' (신청함) to submit request. "
                f"(parameter.claim_status)")
            # 'F' (신청안함)
        return claim_status

    @staticmethod
    def validate_claim_reason_type(claim_reason_type):
        if claim_reason_type is not None:
            raise serializers.ValidationError("Claim reason type cannot be set through this api, set default to null. "
                                              "(parameter.claim_reason_type).")
        # if value not in ['K', 'A', 'B', 'F', 'I']:
        #     raise serializers.ValidationError("Invalid claim reason type. Must be one of 'K', 'A', 'B', 'F', 'I'.")
        # return value

    @staticmethod
    def validate_claim_reason(claim_reason):
        if claim_reason is not None:
            raise serializers.ValidationError("Claim reason cannot be set through this api, set default to null. "
                                              "(parameter.claim_reason).")

    def update(self, instance, validated_data):
        claim_type = validated_data.get('claim_type')
        claim_status = validated_data.get('claim_status')
        claim_reason_type = validated_data.get('claim_reason_type')
        claim_reason = validated_data.get('claim_reason')
        claim_quantity = instance.buy_ea

        status = None

        if claim_status == 'T':  # always T to apply request
            if claim_type == 'C':
                instance.status = 'CANCEL_REQUEST'
                instance.claim_status = 'CANCEL_REQUEST'
                status = 'CANCEL_REQUEST'
            elif claim_type == 'R':
                instance.status = 'RETURN_REQUEST'
                instance.claim_status = 'RETURN_REQUEST'
                status = 'RETURN_REQUEST'

        all_items = OrderProduct.objects.filter(ono=instance.ono).values_list('no', flat=True)

        check_item_process = OrderProduct.objects.filter(
            ono=instance.ono, status=status).exclude(no=instance.no).values_list('no', flat=True)

        check_item_process = set(check_item_process)

        check_item_process.add(instance.no)
        if status:
            if set(all_items) == check_item_process:
                Order.objects.filter(ono=instance.ono).update(status=status)

        # instance.claim_reason_type = validated_data.get('claim_reason_type')
        # instance.claim_reason = validated_data.get('claim_reason', '')
        # instance.claim_quantity = validated_data.get('claim_quantity')

        instance.save()

        # # wm_cs insert
        # order_instance = Order.objects.get(ono=instance.ono)
        # member_no = order_instance.member_no
        # member_id = order_instance.member_id
        # name = order_instance.buyer_name
        # phone = order_instance.buyer_phone
        # email = order_instance.buyer_email
        # current_timestamp = int(time.time())
        # if claim_type == 'C':
        #     cate1 = '2'
        #     cate2 = '12'
        #     title = 'API 취소요청(C)'
        #     content = 'API 취소요청(C)'
        # elif claim_type == 'R':
        #     cate1 = '2'
        #     cate2 = '16'
        #     title = 'API 반품요청(R)'
        #     content = 'API 반품요청(R)'
        # else:
        #     cate1 = ''
        #     cate2 = ''
        #     title = ''
        #     content= ''

        # CustomerConsultation.objects.create(
        #     member_no=member_no,
        #     member_id=member_id,
        #     name=name,
        #     ono=instance.ono,
        #     cate1=cate1,
        #     cate2=cate2,
        #     title=title,
        #     content=content,
        #     reg_date=current_timestamp,
        #     reply='',
        #     reply_date=None,
        #     reply_ok='N',
        #     mail_accept='N',
        #     sms_accept='N',
        #     phone=phone,
        #     email=email,
        #     updir='',
        #     upfile1='',
        #     upfile2='',
        #     reason=instance.claim_reason,
        #     reply_id='',
        #     mng_memo=''
        # )

        self.context['extra_info'] = {
            'shop_no': 1,
            'claim_type': claim_type,
            'claim_status': claim_status,
            'claim_reason_type': claim_reason_type,
            'claim_reason': claim_reason,
            'claim_quantity': claim_quantity,
        }

        return instance

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        extra_info = self.context.get('extra_info', {})
        representation.update(extra_info)
        return representation

    class Meta:
        model = OrderProduct
        fields = ["shop_no", "order_id", "order_item_code", "claim_type", "claim_status", "claim_reason_type",
                  "claim_reason", "claim_quantity", "multi_invoice"]