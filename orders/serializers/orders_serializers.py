import datetime

from django.db import transaction
from django.db.models import Sum, Q, Subquery, OuterRef, IntegerField
from django.db.models.functions import Cast
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
import pytz

from customers.models import Member, CustomerConsultation
from orders.models.orders_models import Order, OrderProduct, OrderPayment, OrderProductLog, OrderStatLog
from django.utils import timezone

from orders.serializers.cancellation_serializers import CancellationSerializer
from orders.serializers.exchange_serializers import ExchangeSerializer
from orders.serializers.orders_buyer_serializers import OrderBuyerSerializer
from orders.serializers.orders_items_serializers import OrderItemSerializer
from orders.serializers.orders_receivers_serializers import OrderReceiversSerializer
from orders.serializers.refund_serializers import RefundRetrieveSerializer
from orders.serializers.return_serializers import ReturnSerializer
from orders.utils.constant import CONST_PAYTYPES, CONST_ALL_STATUS, CONST_BASE_PAYMENT_METHOD_REVERSE, \
    CONST_BASE_PROCESS_STATUS, CONST_BASE_PROCESS_STATUS_REVERSE, CONST_BASE_PAYMENT_METHOD_REVERSE_STRING_ENUM, \
    CONST_MAPPING_ORDER_SHIPPING_STATUS, CONST_BASE_ORDER_STATUS, CONST_DATE_TYPE_FILTERING_DOES_NOT_SUPPORT, \
    CONST_DATE_TYPE_FILTERING, CONST_BASE_PAYMENT_METHOD, CONST_MAPPING_DATE_TYPE_FILTERING
from orders.utils.utils import generate_order_number, manipulate_input_order_code, order_embed_fields, \
    order_serializer_fields
from products.models.products_filed_models import ProductFiled
from products.models.products_models import Product, ProductGift
from shipping.models import DeliveryUrl, ProductDeliverySet
from utils.base_serializer import BaseModelSerializer, BaseSerializer, CustomFloatField, UnixTimestampField, \
    CustomBooleanField, CustomListSerializer, CustomCharField


class OrderProductSerializer(BaseModelSerializer):
    quantity = serializers.IntegerField(source='buy_ea', help_text="Order product quantity")
    order_id = serializers.CharField(source='ono', help_text="Order number")
    product_no = serializers.IntegerField(source='pno', help_text="Product number")
    dlv_hold = CustomBooleanField(inpfname='dlv_hold', required=False, default='N')
    addr_changed = CustomBooleanField(inpfname='addr_changed', required=False, default='N')
    no_cpn = CustomBooleanField(inpfname='no_cpn', required=False, default='N')
    date1 = serializers.SerializerMethodField(read_only=True)
    date2 = serializers.SerializerMethodField(read_only=True)
    date3 = serializers.SerializerMethodField(read_only=True)
    date4 = serializers.SerializerMethodField(read_only=True)
    date5 = serializers.SerializerMethodField(read_only=True)
    date6 = serializers.SerializerMethodField(read_only=True)
    repay_date = UnixTimestampField(help_text="Repay date")

    @extend_schema_field({'type': 'string'})
    def get_date1(self, obj):
        if not obj.date1 or obj.date1.timestamp() <= 0:
            return None
        return obj.date1

    @extend_schema_field({'type': 'string'})
    def get_date2(self, obj):
        if not obj.date2 or obj.date2.timestamp() <= 0:
            return None
        return obj.date2

    @extend_schema_field({'type': 'string'})
    def get_date3(self, obj):
        if not obj.date3 or obj.date3.timestamp() <= 0:
            return None
        return obj.date3

    @extend_schema_field({'type': 'string'})
    def get_date4(self, obj):
        if not obj.date4 or obj.date4.timestamp() <= 0:
            return None
        return obj.date4

    @extend_schema_field({'type': 'string'})
    def get_date5(self, obj):
        if not obj.date5 or obj.date5.timestamp() <= 0:
            return None
        return obj.date5

    @extend_schema_field({'type': 'string'})
    def get_date6(self, obj):
        if not obj.date6 or obj.date6.timestamp() <= 0:
            return None
        return obj.date6

    class Meta:
        model = OrderProduct
        fields = ["no", "order_id", "product_no", "status", "pay_status", "dlv_status", "decide_status", "date1",
                  "date2", "date3", "date4", "date5", "date6", "name", "quantity", "sell_prc", "total_prc",
                  "prd_dlv_prc", "milage", "total_milage", "member_milage", "event_milage", "option", "option_prc",
                  "option_idx", "complex_no", "dlv_hold", "addr_changed", "no_cpn", "repay_prc", "repay_milage",
                  "repay_date", "repay_prd_dlv_prc", "dlv_no", "dlv_code", "dlv_hold_order", "checkout_ono", "sale0",
                  "sale1", "sale2", "sale3", "sale4", "sale5", "sale6", "sale7", "sale8", "sale9",
                  "r_name", "r_zip", "r_addr1", "r_addr2", "r_phone", "r_cell", "r_message", "fee_rate", "fee_prc",
                  "dlv_type", "cpn_rate", "cpn_fee", "set_pno"]

    def __init__(self, *args, **kwargs):
        fields = kwargs.pop("fields", None)

        if fields:
            for item in dict(self.fields):
                if item not in fields:
                    self.fields.pop(item)

        super().__init__(*args, **kwargs)


class OrderProductRequestSerializer(BaseModelSerializer):
    product_no = serializers.IntegerField(source='pno', help_text="Product number")
    quantity = serializers.IntegerField(source='buy_ea', help_text="Order product quantity")
    tracking_no = serializers.CharField(
        source='dlv_no', required=False, allow_null=True, allow_blank=True, help_text="Delivery company number")
    shipping_company_code = serializers.CharField(
        source='dlv_code', required=False, allow_null=True, allow_blank=True, help_text="Delivery code")
    # dlv_prc = serializers.FloatField(default=0, required=False, allow_null=True, help_text="Delivery price")
    # sell_prc = serializers.FloatField(help_text="Selling price")
    # prd_dlv_prc = serializers.FloatField(default=0, help_text="Product delivery price")
    # prd_milage = serializers.FloatField(default=0, help_text="Product mileage")
    # member_milage = serializers.IntegerField(default=0, help_text="Member mileage")

    class Meta:
        model = OrderProduct
        fields = ['product_no', 'quantity', 'tracking_no', 'shipping_company_code']

    @staticmethod
    def validate_quantity(quantity):
        if quantity <= 0:
            raise serializers.ValidationError('[products.quantity] is invalid. (parameter.products.quantity)')
        return quantity

    @staticmethod
    def validate_sell_prc(sell_prc):
        if sell_prc <= 0:
            raise serializers.ValidationError('[products.sell_prc] is invalid. (parameter.products.sell_prc)')
        return sell_prc

    @staticmethod
    def validate_prd_dlv_prc(prd_dlv_prc):
        if prd_dlv_prc <= 0:
            raise serializers.ValidationError('[products.prd_dlv_prc] is invalid. (parameter.products.prd_dlv_prc)')
        return prd_dlv_prc

    @staticmethod
    def validate_prd_milage(prd_milage):
        if prd_milage <= 0:
            raise serializers.ValidationError('[products.prd_milage] is invalid. (parameter.products.prd_milage)')
        return prd_milage

    @staticmethod
    def validate_product_no(product_no):
        if not Product.objects.filter(no=product_no).exists():
            raise serializers.ValidationError('[products.product_no] is not found. (parameter.products.product_no)')
        return product_no

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].error_messages['required'] = \
                f'[products.{field}] is a required field. (parameter.products.{field})'
            self.fields[field].error_messages['blank'] = \
                f'[products.{field}] cannot be blank. (parameter.products.{field})'
            self.fields[field].error_messages['null'] = \
                f'[products.{field}] cannot be null. (parameter.products.{field})'
            self.fields[field].error_messages['invalid'] = \
                f'[products.{field}] is invalid. (parameter.products.{field})'


class OrderSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(read_only=True, required=False, default=1, help_text="Shop number")
    currency = serializers.CharField(read_only=True, required=False, default='KRW', help_text="Currency")
    order_id = serializers.CharField(source='ono', read_only=True, help_text="Order number")
    market_id = serializers.CharField(  # Not implemented
        read_only=True, allow_null=True, default="self", help_text="Market ID")
    market_order_info = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Market order info")
    member_id = serializers.CharField(read_only=True, help_text="Member ID")
    member_email = serializers.SerializerMethodField(read_only=True, help_text="Member email")
    member_authentication = serializers.SerializerMethodField(default="F", help_text="Member authentication")

    initial_order_amount = serializers.SerializerMethodField(help_text="initial payment details")

    actual_order_amount = serializers.SerializerMethodField(help_text="""final payment details

Coupon_shipping_feee_amount of the actual payment amount is only exposed when using the automatic calculation of the 
discount amount because it can be distributed by item only when using the automatic calculation function of the 
discount amount is used""")

    billing_name = serializers.CharField(source='buyer_name', read_only=True, help_text="Order name")
    bank_code = serializers.CharField(source='bank', read_only=True, help_text="Bank code")
    bank_code_name = serializers.CharField(source='bank_name', read_only=True, help_text="Bank name")

    payment_method = serializers.SerializerMethodField(help_text="Payment method")

    payment_method_name = serializers.SerializerMethodField(help_text="Payment method name")

    payment_gateway_name = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Payment gateway name")

    sub_payment_method_name = serializers.CharField(  # Not implemented
        read_only=True, default=None, allow_null=True, allow_blank=True,
        help_text="International payment method name")
    sub_payment_method_code = serializers.CharField(  # Not implemented
        read_only=True, default=None, allow_null=True, allow_blank=True,
        help_text="International payment method code")

    transaction_ids = serializers.CharField(  # Not implemented
        read_only=True, default=None, allow_null=True, allow_blank=True, help_text="Transaction IDs")

    paid = serializers.SerializerMethodField(
        read_only=True, default='F', help_text="Whether paid or not")

    cancelled = serializers.SerializerMethodField(
        read_only=True, default='F', help_text="Whether cancelled or not")

    order_date = UnixTimestampField(source='date1', read_only=True, help_text="Order date")

    first_order = serializers.SerializerMethodField(
        read_only=True, default='F', help_text="Whether first order or not")

    payment_date = UnixTimestampField(source='date2', read_only=True, help_text="Payment date")

    order_from_mobile = CustomBooleanField(
        inpfname='order_from_mobile', source='mobile', default='N', help_text="Order from mobile")

    use_escrow = CustomBooleanField(  # Not implemented
        inpfname='use_escrow', read_only=True, default=None, help_text="Use escrow")

    group_no_when_ordering = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Group number when ordering")

    bank_account_no = serializers.CharField(read_only=True, source='bank', help_text="Bank account number")
    bank_account_owner_name = serializers.CharField(read_only=True, source='bank', help_text="Bank account owner name")
    market_seller_id = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Market seller ID")
    payment_amount = CustomFloatField(inp_field='payment_amount', source="pay_prc", help_text="Payment amount")
    cancel_date = serializers.SerializerMethodField(help_text="Cancel date")
    order_place_name = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Order place name")
    order_place_id = serializers.SerializerMethodField(help_text="Order place ID")
    payment_confirmation = serializers.SerializerMethodField(default='F', help_text="Payment confirmation")
    commission = CustomFloatField(  # Not implemented
        inp_field='commission', read_only=True, default=None, help_text="Commission")
    postpay = serializers.SerializerMethodField(help_text="""Whether postpaid

T: Payment after delivery
F: No payment after delivery""")
    admin_additional_amount = CustomFloatField(  # Not implemented
        inp_field='admin_additional_amount', read_only=True, default=None, help_text="manually input amount")
    additional_shipping_fee = CustomFloatField(  # Not implemented
        inp_field='additional_shipping_fee', read_only=True, default=None, help_text="Additional shipping fee")
    international_shipping_insurance = CustomFloatField(  # Not implemented
        inp_field='international_shipping_insurance', read_only=True, default=None,
        help_text="International shipping insurance")
    additional_handling_fee = CustomFloatField(  # Not implemented
        inp_field='additional_handling_fee', read_only=True, default=None, help_text="Additional handling fee")

    shipping_type = serializers.SerializerMethodField(help_text="""Delivery type

Shipping delivery type. Whether domestic shipping or abroad shipping.

A: Domestic
B: Overseas""")

    shipping_type_text = serializers.SerializerMethodField(help_text="""Delivery type

Description of shipping type. Whether domestic shipping or abroad shipping.""")
    shipping_status = serializers.SerializerMethodField(help_text="""Delivery status
    
F: Awaiting shipment
M: In transit
T: Delivered
W: Shipment on hold
X: Awaiting confirmation""")

    shipping_fee_detail = serializers.SerializerMethodField(help_text="Shipping fee detail")

    regional_surcharge_detail = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Regional surcharge detail")

    wished_delivery_date = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Wished delivery date")
    wished_delivery_time = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Wished delivery time")
    wished_carrier_id = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Wished carrier ID")
    wished_carrier_name = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Wished carrier name")
    return_confirmed_date = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Return confirmed date")
    total_supply_price = serializers.SerializerMethodField(help_text="Total supply price")
    naver_point = CustomFloatField(
        inp_field='naver_point', source='point_use', help_text="Naver point")
    additional_order_info_list = serializers.SerializerMethodField(help_text="Additional order info list")

    store_pickup = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Store pickup")
    easypay_name = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Easypay name")
    loan_status = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Loan status")
    subscription = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Subscription")

    multiple_addresses = serializers.SerializerMethodField(help_text="Multiple addresses")

    exchange_rate = CustomFloatField(  # Not implemented
        inp_field='exchange_rate', read_only=True, default=None, help_text="Exchange rate")
    first_payment_method = serializers.SerializerMethodField(default=None, help_text="First payment method")

#     add_info0 = serializers.CharField(
#         required=False, default='', allow_null=True, allow_blank=True, help_text="""Restrict delivery time
#
# 1: ''
# 2: '06:00까지'
# 3: '06:00~10:00'
# """)

    naverpay_payment_information = serializers.CharField(  # Not implemented
        read_only=True, default=None, help_text="Naverpay payment information")
    market_discount_info = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    include_tax = serializers.CharField(  # Not implemented
        read_only=True, default='F')
    tax_detail = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    service_type = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    service_data = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    social_member_code = serializers.CharField(  # Not implemented
        read_only=True, default=None, allow_null=True, allow_blank=True, help_text="Social member code")

    social_name = serializers.CharField(  # Not implemented
        read_only=True, default=None, allow_null=True, allow_blank=True, help_text="Social name")

    def __init__(self, *args, **kwargs):
        fields = kwargs.pop("fields", None)

        if fields:
            for item in dict(self.fields):
                if item not in fields:
                    self.fields.pop(item)

        super().__init__(*args, **kwargs)

    @staticmethod
    def validate_pay_type(pay_type):
        if pay_type not in CONST_PAYTYPES.keys():
            raise serializers.ValidationError('[pay_type] is invalid. (parameter.pay_type)')

        return pay_type

    @staticmethod
    def validate_add_info0(add_info0):
        if add_info0 not in ('06:00까지', '06:00~10:00', ''):
            raise serializers.ValidationError('[add_info0] is invalid. (parameter.add_info0)')
        return add_info0

    @extend_schema_field({'type': 'string'})
    def get_member_email(self, obj):
        if obj.member_id:
            try:
                return Member.objects.only('email').get(member_id=obj.member_id).email
            except Exception as ex:
                return ''
        return ''

    @extend_schema_field({'type': 'string'})
    def get_payment_confirmation(self, obj):
        # try:
        #     confirm = OrderPayment.objects.only('confirm_id').filter(ono=obj.ono).first().confirm_id
        #     return 'T' if confirm else 'F'
        # except Exception as ex:
        #     return 'F'
        return 'T' if obj.date2 != 0 else 'F'

    @extend_schema_field({'type': 'string'})
    def get_member_authentication(self, obj):
        try:
            number_14_limit = Member.objects.only('number_14_limit').filter(
                member_id=obj.member_id).first().number_14_limit
            return 'T' if number_14_limit == 'Y' else 'F'
        except Exception as ex:
            return 'F'

    @extend_schema_field({'type': 'string', 'format': 'binary', 'example': 'etc'})
    def get_payment_method(self, obj):
        # payment_method = OrderPayment.objects.filter(ono=obj.ono).values_list('pay_type', flat=True).distinct()
        # response_payment_method = [CONST_BASE_PAYMENT_METHOD_REVERSE.get(i, '') for i in list(payment_method)]
        # response_payment_method = [i for i in response_payment_method if i != 'etc']
        #
        # return list(response_payment_method)
        return CONST_BASE_PAYMENT_METHOD_REVERSE.get(obj.pay_type, 'etc')

    @extend_schema_field({'type': 'string', 'format': 'binary', 'example': 'SamsungPay'})
    def get_payment_method_name(self, obj):
        # payment_method = OrderPayment.objects.filter(ono=obj.ono).values_list('pay_type', flat=True).distinct()
        #
        # response_payment_method = [
        #     CONST_BASE_PAYMENT_METHOD_REVERSE_STRING_ENUM.get(i, '') for i in list(payment_method)]
        # response_payment_method = [i for i in response_payment_method if i != '']
        #
        # return list(response_payment_method)
        return CONST_BASE_PAYMENT_METHOD_REVERSE_STRING_ENUM.get(obj.pay_type, None)

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_paid(self, obj):
        return 'T' if obj.date2 != 0 else 'F'

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_cancelled(self, obj):
        return 'T' if obj.status == 'CANCEL_DONE' else 'F'

    @extend_schema_field({'type': 'string'})
    def get_first_order(self, obj):
        member_id = obj.member_id
        if member_id:
            first_order_id = Order.objects.filter(
                member_id=obj.member_id).order_by('no').values_list('ono', flat=True).first()
            return 'T' if first_order_id == obj.ono else 'F'
        return 'F'

    @extend_schema_field({'type': 'string'})
    def get_first_payment_method(self, obj):
        # payment_method = OrderPayment.objects.filter(ono=obj.ono).values_list('pay_type', flat=True).distinct()
        # response_payment_method = [CONST_BASE_PAYMENT_METHOD_REVERSE.get(i, '') for i in list(payment_method)]
        # response_payment_method = [i for i in response_payment_method if i != '']
        # return response_payment_method[0] if response_payment_method else ''
        return CONST_BASE_PAYMENT_METHOD_REVERSE.get(obj.pay_type, 'etc')

    @extend_schema_field({'type': 'string', 'example': None})
    def get_order_place_id(self, obj):
        if obj.talkstore == 'Y':
            return 'shopk'
        if obj.smartstore == 'Y':
            return 'shopn'
        return None

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_postpay(self, obj):
        return 'T' if obj.pay_type == '26' else 'F'

    @extend_schema_field({'type': 'string', 'example': '2021-01-01T00:20:28+0900'})
    def get_cancel_date(self, obj):
        if obj.status == 'CANCEL_DONE':
            reg_date = OrderPayment.objects.filter(ono=obj.ono, pno="@@").exclude(pno2="@@").first().reg_date
            if not reg_date:
                return None
            return timezone.datetime.fromtimestamp(reg_date, tz=pytz.timezone('Asia/Seoul')).strftime(
                "%Y-%m-%dT%H:%M:%S%z")

        return None

    @extend_schema_field({'type': 'string', 'example': 'A'})
    def get_shipping_type(self, obj):
        return 'A' if obj.delivery_com is None else 'B'

    @extend_schema_field({'type': 'string', 'example': 'Domestic shipping'})
    def get_shipping_type_text(self, obj):
        return 'Domestic shipping' if obj.delivery_com is None else 'Aboard shipping'

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_shipping_status(self, obj):
        return CONST_MAPPING_ORDER_SHIPPING_STATUS.get(obj.status, None)

    @extend_schema_field({'type': 'string', 'example': None})
    def get_shipping_fee_detail(self, obj):
        opnos = OrderProduct.objects.filter(
            ono=obj.ono, status__in=("RETURN_DONE", "CANCEL_DONE")).values_list('no', flat=True)
        if obj.status in ("RETURN_DONE", "CANCEL_DONE"):
            return [
                {
                    "shipping_group_code": None,
                    "supplier_code": None,
                    "shipping_fee": f"{obj.dlv_prc:.2f}",
                    "cancel_shipping_fee": "0.00",
                    "additional_shipping_fee": "0.00",
                    "refunded_shipping_fee": "0.00",
                    "return_shipping_fee": f"{obj.dlv_prc:.2f}",
                    "items": [
                        f"{obj.ono}-{no}" for no in opnos
                    ]
                }
            ]
        else:
            return [
                {
                    "shipping_group_code": None,
                    "supplier_code": None,
                    "shipping_fee": "0.00",
                    "cancel_shipping_fee": "0.00",
                    "additional_shipping_fee": "0.00",
                    "refunded_shipping_fee": "0.00",
                    "return_shipping_fee": "0.00",
                    "items": None
                }
            ]

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_total_supply_price(self, obj):
        order_products = OrderProduct.objects.filter(ono=obj.ono).values_list('pno', flat=True)

        total_supply_price = Product.objects.filter(no__in=order_products).aggregate(total=Sum('origin_prc'))['total']

        return f"{total_supply_price:.2f}" if total_supply_price else "0.00"

    @extend_schema_field({'type': 'string', 'example': []})
    def get_additional_order_info_list(self, obj):
        return [
            {
                "id": 1,
                "name": "addtional info1",
                "value": obj.add_info0,
                "input_type": "A",
                "product_type": "A",
            },
            {
                "id": 2,
                "name": "addtional info2",
                "value": obj.add_info1,
                "input_type": "A",
                "product_type": "A",
            },
            {
                "id": 3,
                "name": "addtional info3",
                "value": obj.add_info2,
                "input_type": "A",
                "product_type": "A",
            }
        ]

    @extend_schema_field({'type': 'string', 'format': 'binary', 'example': {
        "order_price_amount": "5000.00",
        "shipping_fee": "14000.00",
        "points_spent_amount": "0.00",
        "credits_spent_amount": "1500.00",
        "coupon_discount_price": "1000.00",
        "coupon_shipping_fee_amount": "0.00",
        "membership_discount_amount": "0.00",
        "shipping_fee_discount_amount": "5500.00",
        "set_product_discount_amount": "0.00",
        "app_discount_amount": "0.00",
        "point_incentive_amount": "0.00",
        "additional_discount_amount": "0.00",
        "total_amount_due": "0.00",
        "payment_amount": "30000.00",
        "market_other_discount_amount": "0.00",
        "tax": "120.0"
    }})
    def get_initial_order_amount(self, obj):
        sale1 = obj.sale1 if obj.sale1 else 0
        sale2 = obj.sale2 if obj.sale2 else 0
        sale3 = obj.sale3 if obj.sale3 else 0
        sale4 = obj.sale4 if obj.sale4 else 0
        sale5 = obj.sale5 if obj.sale5 else 0
        sale6 = obj.sale6 if obj.sale6 else 0
        sale7 = obj.sale7 if obj.sale7 else 0
        sale8 = obj.sale8 if obj.sale8 else 0
        sale9 = obj.sale9 if obj.sale9 else 0
        coupon_discount_price = sale5 + sale7
        additional_discount_amount = sale2 + sale3 + sale6 + sale8 + sale9
        return {
            "order_price_amount": "0.00" if obj.total_prc is None else f"{obj.total_prc:.2f}",
            "shipping_fee": "0.00" if obj.dlv_prc is None else f"{obj.dlv_prc:.2f}",
            "points_spent_amount":  "0.00" if obj.milage_prc is None else f"{obj.milage_prc:.2f}",
            "credits_spent_amount": "0.00" if obj.emoney_prc is None else f"{obj.emoney_prc:.2f}",
            "coupon_discount_price": f"{coupon_discount_price:.2f}",
            "coupon_shipping_fee_amount": "0.00",  # Sample Ecommerce doesn't have, return 0.00
            "membership_discount_amount": f"{sale4:.2f}",
            "shipping_fee_discount_amount": "0.00",  # Sample Ecommerce doesn't have, return 0.00
            "set_product_discount_amount": f"{sale1:.2f}",
            "app_discount_amount": "0.00",  # Sample Ecommerce doesn't have, return 0.00
            "point_incentive_amount": "0.00",  # Sample Ecommerce doesn't have, return 0.00
            "additional_discount_amount": f"{additional_discount_amount:.2f}",
            "total_amount_due": "0.00",  # Sample Ecommerce doesn't have, return 0.00
            "payment_amount": "0.00" if obj.pay_prc is None else f"{obj.pay_prc:.2f}",
            "market_other_discount_amount": "0.00",  # Sample Ecommerce doesn't have, return 0.00
            "tax": "0.00" if obj.tax is None else f"{obj.tax:.2f}",
        }

    @extend_schema_field({'type': 'string', 'format': 'binary', 'example': {
        "order_price_amount": "5000.00",
        "shipping_fee": "14000.00",
        "points_spent_amount": "0.00",
        "credits_spent_amount": "1500.00",
        "coupon_discount_price": "0.00",
        "coupon_shipping_fee_amount": "0.00",
        "membership_discount_amount": "0.00",
        "shipping_fee_discount_amount": "0.00",
        "set_product_discount_amount": "0.00",
        "app_discount_amount": "0.00",
        "point_incentive_amount": "0.00",
        "total_amount_due": "0.00",
        "payment_amount": "16000.00",
        "market_other_discount_amount": "0.00",
        "tax": "60.0"
    }})
    def get_actual_order_amount(self, obj):
        sale1 = obj.sale1 if obj.sale1 else 0
        sale2 = obj.sale2 if obj.sale2 else 0
        sale3 = obj.sale3 if obj.sale3 else 0
        sale4 = obj.sale4 if obj.sale4 else 0
        sale5 = obj.sale5 if obj.sale5 else 0
        sale6 = obj.sale6 if obj.sale6 else 0
        sale7 = obj.sale7 if obj.sale7 else 0
        sale8 = obj.sale8 if obj.sale8 else 0
        sale9 = obj.sale9 if obj.sale9 else 0
        coupon_discount_price = sale5 + sale7
        additional_discount_amount = sale2 + sale3 + sale6 + sale8 + sale9
        return {
            "order_price_amount": "0.00" if obj.total_prc is None else f"{obj.total_prc:.2f}",
            "shipping_fee": "0.00" if obj.dlv_prc is None else f"{obj.dlv_prc:.2f}",
            "points_spent_amount":  "0.00" if obj.milage_prc is None else f"{obj.milage_prc:.2f}",
            "credits_spent_amount": "0.00" if obj.emoney_prc is None else f"{obj.emoney_prc:.2f}",
            "coupon_discount_price": f"{coupon_discount_price:.2f}",
            "coupon_shipping_fee_amount": "0.00",  # Sample Ecommerce doesn't have, return 0.00
            "membership_discount_amount": f"{sale4:.2f}",
            "shipping_fee_discount_amount": "0.00",  # Sample Ecommerce doesn't have, return 0.00
            "set_product_discount_amount": f"{sale1:.2f}",
            "app_discount_amount": "0.00",  # Sample Ecommerce doesn't have, return 0.00
            "point_incentive_amount": "0.00",  # Sample Ecommerce doesn't have, return 0.00
            "additional_discount_amount": f"{additional_discount_amount:.2f}",
            "total_amount_due": "0.00",  # Sample Ecommerce doesn't have, return 0.00
            "payment_amount": "0.00" if obj.pay_prc is None else f"{obj.pay_prc:.2f}",
            "market_other_discount_amount": "0.00",
            "tax": "0.00" if obj.tax is None else f"{obj.tax:.2f}",
        }

    @extend_schema_field({'type': 'string', 'example': "F"})
    def get_multiple_addresses(self, obj):
        r_zips = OrderProduct.objects.filter(
            ono=obj.ono).exclude(Q(r_zip__isnull=True) | Q(r_zip__exact='')).values_list('r_zip', flat=True).distinct()

        return 'T' if len(r_zips) > 1 else 'F'

    class Meta:
        model = Order
        fields = ["shop_no", "currency", "order_id", "market_id", "market_order_info",  "member_id", "member_email",
                  "member_authentication", "billing_name", "bank_code", "bank_code_name", "payment_method",
                  "payment_method_name", "payment_gateway_name", "sub_payment_method_name", "sub_payment_method_code",
                  "transaction_ids", "paid", "cancelled", "order_date", "first_order", "payment_date",
                  "order_from_mobile", "use_escrow", "group_no_when_ordering", "initial_order_amount",
                  "actual_order_amount", "bank_account_no", "bank_account_owner_name", "market_seller_id",
                  "payment_amount", "cancel_date", "order_place_name", "order_place_id", "payment_confirmation",
                  "commission", "postpay", "admin_additional_amount", "additional_shipping_fee",
                  "international_shipping_insurance", "additional_handling_fee", "shipping_type", "shipping_type_text",
                  "shipping_status", "wished_delivery_date", "wished_delivery_time", "wished_carrier_id",
                  "wished_carrier_name", "return_confirmed_date", "total_supply_price", "naver_point",
                  "additional_order_info_list", "store_pickup", "easypay_name", "loan_status", "subscription",
                  "shipping_fee_detail", "regional_surcharge_detail", "multiple_addresses", "exchange_rate",
                  "first_payment_method", "naverpay_payment_information", "market_discount_info", "include_tax",
                  "tax_detail", "service_type", "service_data",'social_member_code', 'social_name']

    def create(self, validated_data):
        with transaction.atomic():
            products = Product.objects.only('no', 'prd_type', 'name', 'sell_prc').filter(
                no__in=[product.get('pno', None) for product in validated_data.get('products')]
            ).values('no', 'prd_type', 'name', 'sell_prc')

            order = Order.objects.create(
                ono=generate_order_number(),
                s_order_id='',
                pay_type=validated_data.get('pay_type'),
                buyer_name=validated_data.get('buyer_name'),
                buyer_phone=validated_data.get('buyer_phone', ''),
                buyer_cell=validated_data.get('buyer_cell'),
                buyer_email=validated_data.get('buyer_email'),
                addressee_name=validated_data.get('addressee_name', ''),
                addressee_zip=validated_data.get('addressee_zip', ''),
                addressee_addr1=validated_data.get('addressee_addr1', ''),
                addressee_addr2=validated_data.get('addressee_addr2', ''),
                addressee_phone=validated_data.get('addressee_phone', ''),
                addressee_cell=validated_data.get('addressee_cell', ''),
                stat='1',
                status='PAY_WAITING',
                has_set='N',
                date1=timezone.now().timestamp(),
                # member_no=validated_data.get('member_no', 0),
                # member_id=validated_data.get('member_id', ''),
                bank=validated_data.get('bank', ''),
                bank_name=validated_data.get('bank_name', ''),
                sms=validated_data.get('sms', 'N'),
                mail_send=validated_data.get('mail_send', 'N'),
                total_prc=validated_data.get('total_prc', 0),
                prd_prc=validated_data.get('prd_prc', 0),
                dlv_prc=validated_data.get('dlv_prc', 0),
                pay_prc=validated_data.get('pay_prc', 0),
                prd_dlv_prc=0,
                milage_prc=0,
                emoney_prc=0,
                point_use=0,
                sale0=0,
                sale1=0,
                sale2=0,
                sale3=0,
                sale4=0,
                sale5=0,
                sale6=0,
                sale7=0,
                sale8=0,
                sale9=0,
                member_milage=0,
                repay_prc=0,
                repay_milage=0,
                repay_date=0,
                milage_down='N',
                milage_down_date=None,
                milage_recharge='N',
                milage_recharge_date=0,
                emoney_recharge='N',
                emoney_recharge_date=0,
                dlv_type='1',
                print=0,
                ext_date=0,
                receive_date=0,
                bk_no=0,
                checkout='N',
                checkout_last=0,
                memo_cnt=0,
                smartstore_last=0,
                account_stat='0',
                tax=0,
                del_stat=1,
                del_date=0,

                talkstore='N',
                smartstore='N',

                total_milage=validated_data.get('total_milage', 0),
                title=' / '.join([product.get('name', '') for product in products]),
                add_info0=validated_data.get('add_info0', None),
                del_admin=0,
                tax_receipt='N',
                member_no=0,
                date2=0,
                date3=0,
                date4=0,
                date5=0,
                date6=0,
                mobile='N',
            )

            products = {product.get('no'): product for product in products}

            order_products = []

            order_total_prc = 0

            for product in validated_data.get('products'):
                total_prc = products[product.get('pno')].get('sell_prc', 0) * product.get('buy_ea')
                order_total_prc += total_prc
                order_products.append(OrderProduct(
                    ono=order.ono,
                    pno=product.get('pno'),
                    buy_ea=product.get('buy_ea'),
                    prd_dlv_prc=product.get('prd_dlv_prc', 0),
                    total_milage=product.get('total_milage', 0),
                    status='PAY_WAITING',
                    pay_status='PAY_WAITING',
                    dlv_status='STANDBY',
                    claim_status='',
                    prd_type='1',
                    stat='1',
                    ostat=0,
                    decide_status='DECIDED_NOT_YET',
                    name=products[product.get('pno')].get('name', ''),
                    sell_prc=products[product.get('pno')].get('sell_prc', 0),
                    total_prc=total_prc,
                    milage=0,
                    event_milage=0,
                    member_milage=product.get('member_milage', 0),
                    complex_no=0,
                    repay_prc=0,
                    repay_milage=0,
                    repay_date=0,
                    repay_prd_dlv_prc=0,
                    anx_no=0,
                    dlv_hold='N',
                    dlv_hold_order=0,
                    checkout_ono='',
                    sale0=0,
                    sale1=0,
                    sale2=0,
                    sale3=0,
                    sale4=0,
                    sale5=0,
                    sale6=0,
                    sale7=0,
                    sale8=0,
                    sale9=0,
                    r_name=order.addressee_name,
                    r_zip=order.addressee_zip,
                    r_addr1=order.addressee_addr1,
                    r_addr2=order.addressee_addr2,
                    r_phone=order.addressee_phone,
                    r_cell=order.addressee_cell,
                    r_message=order.dlv_memo if order.dlv_memo is not None else '',
                    del_stat=1,
                    print=0,
                    addr_changed='N',
                    talkstore_ono=0,
                    talkstore_deliveryamount=0,
                    external_last_chg=0,
                    partner_no=0,
                    fee_rate=0,
                    fee_prc=0,
                    dlv_type=0,
                    cpn_rate=0,
                    cpn_fee=0,
                    account_idx=0,
                    prdcpn_no='',
                    set_pno=0,
                    set_idx=0,
                    no_cpn='N',
                    date1=timezone.datetime.utcfromtimestamp(0),
                    date2=timezone.datetime.utcfromtimestamp(0),
                    date3=timezone.datetime.utcfromtimestamp(0),
                    date4=timezone.datetime.utcfromtimestamp(0),
                    date5=timezone.datetime.utcfromtimestamp(0),
                    date6=timezone.datetime.utcfromtimestamp(0),
                ))

            order.total_prc = order_total_prc + order.dlv_prc if order.dlv_prc else order_total_prc
            order.pay_prc = order_total_prc + order.dlv_prc if order.dlv_prc else order_total_prc
            order.prd_prc = order_total_prc
            order.save()

            OrderPayment.objects.create(
                ono=order.ono,
                pno="@" + "@".join(str(prd) for prd in products.keys()) + "@",
                pno2="@@",
                pay_type=order.pay_type,
                amount=order.total_prc,
                dlv_prc=order.dlv_prc,
                add_dlv_prc=0,
                ex_dlv_prc=0,
                ex_dlv_type='',
                emoney_prc=0,
                milage_prc=0,
                repay_emoney=0,
                repay_milage=0,
                cpn_no=0,
                type=0,
                stat=1,
                reason='',
                comment='',
                bank=order.bank,
                bank_name=order.bank_name,
                bank_account='',
                reg_id='admin',
                reg_date=timezone.now().timestamp(),
                confirm_id='',
                confirm_date=0,
                ccno=0,
            )

            OrderProduct.objects.bulk_create(
                order_products
            )

            return order.ono


class OrderProductLogSerializer(BaseModelSerializer):
    no = serializers.CharField(read_only=True, help_text="Unique number")
    order_id = serializers.CharField(source='ono', help_text="Order number")
    opno = serializers.CharField(help_text="Order product number")
    pno = serializers.CharField(help_text="Product number")
    pay_status = serializers.CharField(help_text="Payment status")
    pay_status_o = serializers.CharField(help_text="Payment status order")
    dlv_status = serializers.CharField(help_text="Delivery status")
    dlv_status_o = serializers.CharField(help_text="Delivery status order")
    decide_status = serializers.CharField(help_text="Decision status")
    decide_status_o = serializers.CharField(help_text="Decision status order")
    claim_status = serializers.CharField(help_text="Claim status")
    claim_status_o = serializers.CharField(help_text="Claim status order")
    dlv_no = serializers.CharField(help_text="Delivery company number")
    dlv_code = serializers.CharField(help_text="Delivery code")
    admin_id = serializers.CharField(help_text="Admin ID")
    member_id = serializers.CharField(help_text="Member ID")
    created_date = UnixTimestampField(source='reg_date', read_only=True, help_text="Registration date")

    class Meta:
        model = OrderProductLog
        fields = ["no", "order_id", "opno", "pno", "pay_status", "pay_status_o", "dlv_status", "dlv_status_o",
                  "decide_status", "decide_status_o", "claim_status", "claim_status_o", "dlv_no", "dlv_code",
                  "admin_id", "member_id", "created_date"]


class OrderDetailSerializer(OrderSerializer):
    buyer = serializers.SerializerMethodField(help_text="Buyer information")
    receivers = serializers.SerializerMethodField(help_text="Receiver information")
    items = serializers.SerializerMethodField(help_text="Order items")
    cancellation = serializers.SerializerMethodField(help_text="Cancellation information")
    refunds = serializers.SerializerMethodField(help_text="Refund information")
    exchange = serializers.SerializerMethodField(help_text="Exchange information")
    returns = serializers.SerializerMethodField(help_text="Return information")

    def __init__(self, *args, **kwargs):
        fields = kwargs.pop("fields", [])
        embed = kwargs.pop("embed", [])

        if fields:
            for item in dict(self.fields):
                if item not in fields and item in order_serializer_fields:
                    self.fields.pop(item)

        for item in dict(self.fields):
            if item not in embed and item in order_embed_fields:
                self.fields.pop(item)

        super().__init__(*args, **kwargs)

    @extend_schema_field({'type': "string", 'format': 'binary',
                          'example': None})
    def get_buyer(self, obj):
        try:
            order_log = OrderStatLog.objects.only('admin_no', 'admin_id').filter(
                ono=obj.ono).order_by('-reg_date').first()
            order_log = {
                'admin_no': order_log.admin_no,
                'admin_id': order_log.admin_id
            }
        except Exception as ex:
            print('Error retrieve order log:', ex)
            order_log = {
                'admin_no': None,
                'admin_id': None
            }
        serializer = OrderBuyerSerializer(obj, context={'order_log': order_log})

        return serializer.data

    @extend_schema_field({'type': "string", 'format': 'binary', 'example': None})
    def get_receivers(self, obj):
        order_items = self.context['order_items']

        serializer = OrderReceiversSerializer(order_items, many=True)
        unique_receivers = {}
        for receiver in serializer.data:
            key = (
                receiver['name'],
                receiver['phone'],
                receiver['cellphone'],
                receiver['zipcode'],
                receiver['address1'],
                receiver['address2']
            )
            unique_receivers[key] = receiver

        return list(unique_receivers.values())

    @extend_schema_field({'type': "string", 'format': 'binary', 'example': None})
    def get_items(self, obj):

        order_items_queryset = self.context['order_items']
        order_items = order_items_queryset.values('no', 'pno', 'complex_no', 'dlv_no')

        products = [item['pno'] for item in order_items]
        order_products_no = [item['no'] for item in order_items]
        erp_complex = [item['complex_no'] for item in order_items]
        dlv_nos = [item['dlv_no'] for item in order_items]

        products_mapping = Product.objects.filter(no__in=products).values()
        delivery_set_nos = [item['delivery_set'] for item in products_mapping]

        products_mapping = {product['no']: product for product in products_mapping}
        order_payment_mapping = OrderPayment.objects.filter(
            ono=obj.ono, stat__in=[1, 2], type=1).values(
            'no', 'ono', 'bank', 'bank_account', 'bank_name', 'reason').first()

        product_gifts = ProductGift.objects.filter(complex_no__in=erp_complex).values('complex_no', 'attach_items')
        product_gifts_mapping = {gift['complex_no']: gift['attach_items'] for gift in product_gifts}

        delivery = DeliveryUrl.objects.filter(no__in=dlv_nos).values('no', 'name')
        delivery_mapping = {dlv['no']: dlv['name'] for dlv in delivery}

        product_filed = ProductFiled.objects.filter(pno__in=products).values('pno', 'fno', 'value')
        product_filed_mapping = {(filed['pno'], filed['fno']): filed['value'] for filed in product_filed}

        product_delivery = ProductDeliverySet.objects.filter(
            no__in=delivery_set_nos).values('no', 'delivery_type', 'delivery_loop_type')
        product_delivery_mapping = {delivery['no']: delivery for delivery in product_delivery}

        order_product_log_sub_queries = {
            'RETURN_COLLECTING': Subquery(
                OrderProductLog.objects.filter(
                    opno=OuterRef('opno'),
                    claim_status='RETURN_COLLECTING'
                ).order_by('-no').values('reg_date')[:1]
            ),
            'RETURN_REQUEST': Subquery(
                OrderProductLog.objects.filter(
                    opno=OuterRef('opno'),
                    claim_status='RETURN_REQUEST'
                ).order_by('-no').values('reg_date')[:1]
            ),
            'RETURN_DONE': Subquery(
                OrderProductLog.objects.filter(
                    opno=OuterRef('opno'),
                    claim_status='RETURN_DONE'
                ).order_by('-no').values('reg_date')[:1]
            ),
            'CANCEL_REQUEST': Subquery(
                OrderProductLog.objects.filter(
                    opno=OuterRef('opno'),
                    claim_status='CANCEL_REQUEST'
                ).order_by('-no').values('reg_date')[:1]
            ),
            'EXCHANGE_REQUEST': Subquery(
                OrderProductLog.objects.filter(
                    opno=OuterRef('opno'),
                    claim_status='EXCHANGE_REQUEST'
                ).order_by('-no').values('reg_date')[:1]
            ),
            'EXCHANGE_DONE': Subquery(
                OrderProductLog.objects.filter(
                    opno=OuterRef('opno'),
                    claim_status='EXCHANGE_DONE'
                ).order_by('-no').values('reg_date')[:1]
            ),
        }

        order_product_log = OrderProductLog.objects.filter(opno__in=order_products_no).annotate(
            order_product_no=Cast('opno', IntegerField()),
            latest_return_collecting=order_product_log_sub_queries['RETURN_COLLECTING'],
            latest_return_request=order_product_log_sub_queries['RETURN_REQUEST'],
            latest_return_done=order_product_log_sub_queries['RETURN_DONE'],
            latest_cancel_request=order_product_log_sub_queries['CANCEL_REQUEST'],
            latest_exchange_request=order_product_log_sub_queries['EXCHANGE_REQUEST'],
            latest_exchange_done=order_product_log_sub_queries['EXCHANGE_DONE'],
        ).values('order_product_no', 'latest_return_collecting', 'latest_return_request', 'latest_return_done',
                 'latest_cancel_request', 'latest_exchange_request', 'latest_exchange_done')

        order_product_log_mapping = {log['order_product_no']: log for log in order_product_log}

        # product_option_mapping = {}
        # product_option_set_mapping = {}
        # last_option_name_tracker = {}

        # product_option_set = ProductOptionSet.objects.filter(pno__in=products).values('no', 'pno', 'name')
        # product_option_item = ProductOptionItem.objects.filter(pno__in=products).values('pno', 'no', 'opno', 'iname')
        customer_consultation_mapping = CustomerConsultation.objects.filter(
            ono=obj.ono).values('ono', 'content').first()
        serializer = OrderItemSerializer(
            order_items_queryset, many=True,
            context={
                'products_mapping': products_mapping,
                # 'variants_mapping': variants_mapping,
                'product_gifts_mapping': product_gifts_mapping,
                'product_filed_mapping': product_filed_mapping,
                'delivery_mapping': delivery_mapping,
                'order_payment_mapping': order_payment_mapping if order_payment_mapping else {},
                'customer_consultation_mapping': customer_consultation_mapping if customer_consultation_mapping else {},
                'product_delivery_mapping': product_delivery_mapping,
                'order_product_log_mapping': order_product_log_mapping,
            })

        return serializer.data

    @extend_schema_field({'type': "string", 'format': 'binary', 'example': None})
    def get_cancellation(self, obj):
        try:
            cancellation = []
            related_cancel_items = OrderProduct.objects.filter(
                ono=obj.ono, status__in=['CANCEL_REQUEST', 'CANCEL_DONE', 'CANCEL_REJECT'])
            if not related_cancel_items.exists():
                return None
            payments = OrderPayment.objects.filter(ono=obj.ono, pno='@@', pno2__contains='@')
            cancellations_mapping = {payment.no: payment for payment in payments}

            for order_cancel_id in cancellations_mapping:
                claim_code = f"C{obj.ono}-{order_cancel_id}"
                serializer = CancellationSerializer(
                    data={'claim_code': claim_code},
                    fields=None,
                    context={
                        "order": obj,
                        "related_cancel_items": related_cancel_items,
                        "order_payments": cancellations_mapping[order_cancel_id]
                    })
                serializer.is_valid()
                cancellation.append(serializer.data)

            return cancellation if cancellation else None
        except Exception as ex:
            print("Error retrieving cancellation:", ex)

    @extend_schema_field({'type': "string", 'format': 'binary', 'example': None})
    def get_returns(self, obj):
        try:
            order_id = obj.ono
            data = {'claim_code': f"C{order_id}"}

            order = Order.objects.filter(ono=order_id).first()

            # Store the order object for later use

            # Find related OrderProduct items with specified statuses
            related_return_items = OrderProduct.objects.filter(ono=order_id,
                                                               status__in=['RETURN_REQUEST', 'RETURN_COLLECTING',
                                                                           'RETURN_COLLECT_DONE', 'RETURN_DONE',
                                                                           'RETURN_REJECT'])
            if not related_return_items.exists():
                return None

            # Find related OrderPayment items with specific conditions
            order_payments = OrderPayment.objects.filter(ono=order_id)

            # Apply additional filters to order_payments based on related_return_item_nos
            related_return_item_nos = [str(item.no) for item in related_return_items]
            filtered_order_payments = order_payments.filter(pno='@@').exclude(pno2='@@')

            # Filter to only include payments that reference the related return items
            valid_order_payments = []
            for payment in filtered_order_payments:
                payment_item_nos = payment.pno2.strip('@').split('@')
                if any(item_no in payment_item_nos for item_no in related_return_item_nos):
                    valid_order_payments.append(payment)

            serializer = ReturnSerializer(
                data, context={
                    'order': order,
                    'related_return_items': related_return_items,
                    'order_payments': order_payments,
                    'filtered_order_payments': filtered_order_payments,
                    'valid_order_payments': valid_order_payments
                })
            return serializer.data
        except:
            return None

    @extend_schema_field({'type': "string", 'format': 'binary', 'example': None})
    def get_refunds(self, obj):
        try:
            payments = OrderPayment.objects.filter(ono=obj.ono, amount__lt=0)

            seen_pno2 = set()
            unique_payments = []
            for payment in payments:
                if payment.pno2 not in seen_pno2:
                    unique_payments.append(payment)
                    seen_pno2.add(payment.pno2)

            serializer = RefundRetrieveSerializer(instance=unique_payments,
                                                  context={'order': obj, 'payments': unique_payments})
            return serializer.data
        except Exception as ex:
            # print("Error retrieving refunds:", ex)
            return None

    @extend_schema_field({'type': "string", 'format': 'binary', 'example': None})
    def get_exchange(self, obj):
        try:
            exchange_serializer = ExchangeSerializer(data={}, context={'claim_code': f"B{obj.ono}"}, fields=None)

            exchange_serializer.is_valid()
            return exchange_serializer.data
        except:
            return None

    def to_representation(self, instance):
        resp = super().to_representation(instance)
        if 'returns' in resp:
            resp['return'] = resp.pop('returns')
        return resp

    class Meta:
        model = Order
        fields = ["shop_no", "currency", "order_id", "market_id", "market_order_info",  "member_id", "member_email",
                  "member_authentication", "billing_name", "bank_code", "bank_code_name", "payment_method",
                  "payment_method_name", "payment_gateway_name", "sub_payment_method_name", "sub_payment_method_code",
                  "transaction_ids", "paid", "cancelled", "order_date", "first_order", "payment_date",
                  "order_from_mobile", "use_escrow", "group_no_when_ordering", "initial_order_amount",
                  "actual_order_amount", "bank_account_no", "bank_account_owner_name", "market_seller_id",
                  "payment_amount", "cancel_date", "order_place_name", "order_place_id", "payment_confirmation",
                  "commission", "postpay", "admin_additional_amount", "additional_shipping_fee",
                  "international_shipping_insurance", "additional_handling_fee", "shipping_type", "shipping_type_text",
                  "shipping_status", "wished_delivery_date", "wished_delivery_time", "wished_carrier_id",
                  "wished_carrier_name", "return_confirmed_date", "total_supply_price", "naver_point",
                  "additional_order_info_list", "store_pickup", "easypay_name", "loan_status", "subscription",
                  "shipping_fee_detail", "regional_surcharge_detail", "multiple_addresses", "exchange_rate",
                  "first_payment_method", "naverpay_payment_information", "market_discount_info", "include_tax",
                  "tax_detail", "service_type", "service_data", 'social_member_code', 'social_name',
                  'buyer', 'receivers', 'items', 'cancellation', 'refunds', 'returns', 'exchange']


class CountOrderResponseSerializer(BaseSerializer):
    count = serializers.IntegerField(help_text='Count of orders')


class CountOrdersQueryParamsSerializer(BaseSerializer):
    start_date = serializers.DateField(required=True, help_text="Search Start Date", input_formats=['%Y-%m-%d'])
    end_date = serializers.DateField(required=True, help_text="Search End Date", input_formats=['%Y-%m-%d'])
    order_id = serializers.CharField(required=False, help_text="Order ID")
    order_status = serializers.CharField(required=False, help_text="Order status")
    payment_method = serializers.CharField(required=False, help_text="Payment method")

    @staticmethod
    def validate_start_date(start_date):
        try:
            return datetime.datetime.combine(start_date, datetime.time.min).timestamp()
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError(
                '[start_date] (Y-m-d) is invalid. (parameter.start_date)')

    @staticmethod
    def validate_end_date(start_date):
        try:
            return datetime.datetime.combine(start_date, datetime.time.max).timestamp()
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError(
                '[end_date] (Y-m-d) is invalid. (parameter.end_date)')

    @staticmethod
    def validate_order_id(order_id):
        try:
            return [ono.strip() for ono in order_id.split(',')]
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError(
                '[order_id] is invalid. (parameter.order_id)')

    @staticmethod
    def validate_payment_status(payment_status):  # not used
        payment_status = [pt.strip() for pt in payment_status.split(',')]
        return payment_status

    @staticmethod
    def validate_order_status(order_status):
        order_status = [CONST_BASE_ORDER_STATUS.get(os.strip(), None) for os in order_status.split(',')]
        order_status = [os for os in order_status if os]
        return order_status

    @staticmethod
    def validate_payment_method(payment_method):
        payment_method = [CONST_BASE_PAYMENT_METHOD.get(pm.strip(), '') for pm in payment_method.split(',')]
        payment_method = [pm for pm in payment_method if pm]
        return payment_method

    def validate(self, data):
        if data['start_date'] > data['end_date']:
            raise serializers.ValidationError(
                {'start_date': '[start_date] cannot be greater than [end_date]. '
                               '(parameter.start_date, parameter.end_date)'})

        if data['end_date'] - data['start_date'] > 7890048:
            raise serializers.ValidationError(
                {'start_date': 'The search period cannot exceed 3 months per call. '
                               '(parameter.start_date, parameter.end_date)'}
            )

        return data


class UpdateOrderProductSerializer(serializers.ModelSerializer):
    pno = serializers.IntegerField(help_text="Product number")

    # @staticmethod
    # def validate_pno(pno):
    #     if not Product.objects.filter(no=pno).exists():
    #         raise serializers.ValidationError('[products.pno] is not found. (parameter.products.pno)')
    #     return pno

    class Meta:
        model = OrderProduct
        fields = ['pno']


class UpdateOrderSerializer(BaseModelSerializer):
    order_status = serializers.CharField(source='status', help_text="Update order status")
    dlv_no = serializers.CharField(required=False, allow_null=True, allow_blank=True,
                                   help_text="Delivery company number")
    dlv_code = serializers.CharField(required=False, allow_null=True, allow_blank=True, help_text="Delivery code")

    products = UpdateOrderProductSerializer(write_only=True, many=True, allow_null=False, help_text="Order product")
    pay_type = serializers.IntegerField(required=False, help_text="Payment type")

    @staticmethod
    def validate_products(products):
        if not products:
            raise serializers.ValidationError('[products] is a required field. (parameter.products)')

        return products

    class Meta:
        model = Order
        fields = ['order_status', 'pay_type', 'dlv_no', 'dlv_code', 'products']

    @staticmethod
    def validate_order_status(order_status):
        if order_status not in CONST_ALL_STATUS.keys():
            raise serializers.ValidationError('[status] is invalid. (parameter.status)')

        return order_status

    @staticmethod
    def validate_pay_type(pay_type):
        if pay_type not in CONST_PAYTYPES.keys():
            raise serializers.ValidationError('[pay_type] is invalid. (parameter.pay_type)')

        return pay_type

    def handle_delivery(self, instance, validated_data):
        status = validated_data.get('status', instance.status)
        dlv_no = validated_data.get('dlv_no', 0)
        dlv_code = validated_data.get('dlv_code', '')

        products = validated_data.get('products', [])
        product_numbers = [product.get('pno') for product in products]

        dlv_info = OrderProduct.objects.only('no', 'pno', 'dlv_no', 'dlv_code').filter(
            pno__in=product_numbers, ono=self.instance.ono).values('no', 'pno', 'dlv_no', 'dlv_code')
        dlv_info = {dlv.get('pno'): dlv for dlv in dlv_info}

        order_product_instance = []
        fields_update = ['dlv_no', 'dlv_code', 'status', 'dlv_status']

        for product in products:
            prd_dlv_no = dlv_info.get(product.get('pno')).get('dlv_no')
            prd_dlv_code = dlv_info.get(product.get('pno')).get('dlv_code')
            order_prd_no = dlv_info.get(product.get('pno')).get('no')

            prd_dlv_no = dlv_no if dlv_no else prd_dlv_no
            prd_dlv_code = dlv_code if dlv_code else prd_dlv_code

            if not prd_dlv_no and status in ['DELIVERING', 'DELIVERED']:
                raise serializers.ValidationError(
                    {'dlv_no': f'[dlv_no] is required. (parameter.dlv_no)'})

            if prd_dlv_no and not DeliveryUrl.objects.filter(no=prd_dlv_no).exists():
                raise serializers.ValidationError(
                    {'dlv_no': f'[dlv_no] is not found. (parameter.dlv_no)'})

            if not dlv_code and not prd_dlv_code and status in ['DELIVERING', 'DELIVERED']:
                raise serializers.ValidationError(
                    {'products': f'dlv_code is required. (parameter.dlv_code)'})

            product['dlv_no'] = prd_dlv_no
            product['dlv_code'] = prd_dlv_code
            product['no'] = order_prd_no
            product['status'] = status
            product['dlv_status'] = status

            if status == 'PLACE':
                product['date3'] = timezone.now()
                fields_update.append('date3')
            if status == 'DELIVERING':
                product['date4'] = timezone.now()
                fields_update.append('date4')
            if status == 'DELIVERED':
                product['date5'] = timezone.now()
                fields_update.append('date5')
            order_product_instance.append(OrderProduct(ono=instance.ono, **product))

        if order_product_instance:
            OrderProduct.objects.bulk_update(order_product_instance, fields_update)

        return validated_data

    def handle_payment_waiting(self, instance, validated_data):
        status = 'PAY_WAITING'

        products = validated_data.get('products', [])
        product_numbers = [product.get('pno') for product in products]

        status_info = OrderProduct.objects.only('status').filter(
            pno__in=product_numbers, ono=self.instance.ono).values_list('status', flat=True)

        for stt in status_info:
            if stt not in ('PAY', 'PLACE'):
                raise serializers.ValidationError({'status': '[status] is invalid. (parameter.status)'})

        OrderProduct.objects.filter(ono=instance.ono, pno__in=product_numbers).update(
            status=status, pay_status=status, date1=timezone.now())

        return validated_data

    def handle_payment(self, instance, validated_data):
        status = 'PAYED'

        products = validated_data.get('products', [])
        product_numbers = [product.get('pno') for product in products]

        status_info = OrderProduct.objects.only('status').filter(
            pno__in=product_numbers, ono=self.instance.ono).values_list('status', flat=True)

        for stt in status_info:
            if stt not in ('PAY_WAITING', 'PLACE'):
                raise serializers.ValidationError({'status': '[status] is invalid. (parameter.status)'})

        OrderProduct.objects.filter(ono=instance.ono, pno__in=product_numbers).update(
            status=status, pay_status=status, date2=timezone.now())

        return validated_data

    def handle_decided(self, instance, validated_data):
        status = 'DECIDED'

        products = validated_data.get('products', [])
        product_numbers = [product.get('pno') for product in products]

        status_info = OrderProduct.objects.only('status').filter(
            pno__in=product_numbers, ono=self.instance.ono).values_list('status', flat=True)

        for stt in status_info:
            if stt != 'DELIVERED':
                raise serializers.ValidationError('[status] is invalid. (parameter.status)')

        OrderProduct.objects.filter(ono=instance.ono, pno__in=product_numbers).update(
            status=status, pay_status=status, date6=timezone.now())

        return validated_data

    def handle_cancel(self, instance, validated_data):
        status = validated_data.get('status', '')
        products = validated_data.get('products', [])
        product_numbers = [product.get('pno') for product in products]

        status_info = OrderProduct.objects.only('status').filter(
            pno__in=product_numbers, ono=self.instance.ono).values_list('status', flat=True)

        for stt in status_info:
            if stt not in ('PAY_WAITING', 'PAYED', 'PLACE', 'CANCEL_REQUEST', 'CANCEL_DONE') or stt == status:
                raise serializers.ValidationError(
                    '[status] is invalid. (parameter.status)')

        OrderProduct.objects.filter(ono=instance.no, pno__in=product_numbers).update(
            status=status, claim_status=status
        )

        return validated_data

    def handle_return(self, instance, validated_data):
        status = validated_data.get('status', '')

        products = validated_data.get('products', [])
        product_numbers = [product.get('pno') for product in products]

        status_info = OrderProduct.objects.only('status').filter(
            pno__in=product_numbers, ono=self.instance.ono).values_list('status', flat=True)

        for stt in status_info:
            if stt not in ('DELIVERING', 'DELIVERED', 'DECIDED', 'RETURN_REQUEST', 'RETURN_COLLECT_DONE',
                           'RETURN_DONE') or stt == status:
                raise serializers.ValidationError(
                    '[status] is invalid. (parameter.status)')

        OrderProduct.objects.filter(ono=instance.no, pno__in=product_numbers).update(
            status=status, claim_status=status
        )

        if instance.status == 'RETURN_DONE':
            OrderProduct.objects.filter(ono=instance.no, pno__in=product_numbers).update(
                status='RETURN_DONE', claim_status='RETURN_DONE'
            )

        return validated_data

    def update(self, instance, validated_data):
        with transaction.atomic():
            status = validated_data.get('status', '')
            dlv_no = validated_data.get('dlv_no', 0)
            dlv_code = validated_data.get('dlv_code', '')

            ono = instance.ono

            if status == 'PAY_WAITING':
                instance.date1 = timezone.now().timestamp()
                self.handle_payment_waiting(instance, validated_data)

            if status == 'PAYED':
                instance.date2 = timezone.now().timestamp()
                self.handle_payment(instance, validated_data)

            if status in ('PLACE', 'DELIVERING', 'DELIVERED'):
                if status == 'PLACE':
                    instance.date3 = timezone.now().timestamp()
                if status == 'DELIVERING':
                    instance.date4 = timezone.now().timestamp()
                if status == 'DELIVERED':
                    instance.date5 = timezone.now().timestamp()

                self.handle_delivery(instance, validated_data)

            if status == 'PLACE_HOLD':
                OrderProduct.objects.filter(
                    ono=ono).update(status=instance.status, dlv_status=instance.status)

            if status == 'DECIDED':
                instance.date6 = timezone.now().timestamp()
                self.handle_decided(instance, validated_data)

            # Cancel order
            if status in ('CANCEL_REQUEST', 'CANCEL_DONE'):
                self.handle_cancel(instance, validated_data)

            # Return order
            if status in ('RETURN_REQUEST', 'RETURN_COLLECTING', 'RETURN_DONE'):
                self.handle_return(instance, validated_data)

            instance.status = validated_data.get('status', instance.status)
            instance.dlv_no = dlv_no if dlv_no else instance.dlv_no
            instance.dlv_code = dlv_code if dlv_code else instance.dlv_code

            instance.pay_type = validated_data.get('pay_type', instance.pay_type)
            instance.save()

            return ono


class ListOrdersQueryParamsSerializer(CountOrdersQueryParamsSerializer):
    fields = serializers.CharField(required=False, help_text='Use the "fields" parameter to view specific details')
    date_type = serializers.CharField(required=False, default='order_date', help_text="""Date type

    Date type for search. Default is date of order.""")

    @staticmethod
    def validate_fields(fields):
        try:
            return [field.strip() for field in fields.split(',')]
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[fields] is invalid. (parameter.fields)')

    @staticmethod
    def validate_date_type(date_type):
        """
        order_date: Ordered date
        pay_date: Paid date
        shipbegin_date: Shipped date
        shipend_date: Delivered date
        cancel_date: Order cancelled date
        place_date: Order placed date
        cancel_request_date: Cancellation requested date
        cancel_accept_date: Cancellation accepted date
        cancel_complete_date: Cancelled date
        exchange_request_date: Exchange requested date
        exchange_accept_date: Exchange accepted date
        exchange_complete_date: Exchanged date
        return_request_date: Return requested date
        return_accept_date: Return accepted approved date
        return_complete_date: Returned date
        purchaseconfirmation_date: Purchase confirmation date
        """
        if date_type in CONST_DATE_TYPE_FILTERING_DOES_NOT_SUPPORT:
            raise serializers.ValidationError(
                f'Does not support filtering by [date_type]: {date_type}. (parameter.date_type)')

        if date_type not in CONST_DATE_TYPE_FILTERING:
            raise serializers.ValidationError(
                f'[date_type] is invalid. (parameter.date_type)')

        return CONST_MAPPING_DATE_TYPE_FILTERING.get(date_type, 'date1')


class RetrieveOrderParamsSerializer(BaseSerializer):
    fields = serializers.CharField(required=False, help_text='Retrieve an order with fields parameter')
    embed = serializers.CharField(
        required=False, help_text='Retrieve an order with embed')

    @staticmethod
    def validate_fields(fields):
        try:
            return [field.strip() for field in fields.split(',')]
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[fields] is invalid. (parameter.fields)')

    @staticmethod
    def validate_embed(embed):
        try:
            return [emb.strip() for emb in embed.split(',')]
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[embed] is invalid. (parameter.embed)')


class OrderUpdateSerializer(BaseModelSerializer):
    process_status = serializers.CharField(source='status', help_text="Process status")
    purchase_confirmation = serializers.SerializerMethodField(
        default='F', help_text="Whether the purchase is confirmed")
    collect_points = serializers.CharField(read_only=True, default='F', help_text="Whether to collect points")
    show_shipping_address = serializers.SerializerMethodField(
        default='F', help_text="Whether to show the shipping address")
    order_item_code = CustomListSerializer(
        inp_field='order_item_code', child=CustomCharField(inp_field='order_item_code'), required=True,
        allow_null=False, allow_empty=False,
        error_messages={'empty': '[order_item_code] cannot empty. parameter.order_item_code'},
        help_text="Order item code")

    @staticmethod
    def validate_order_item_code(order_item_code):
        if order_item_code is []:
            raise serializers.ValidationError('[order_item_code] is required. (parameter.order_item_code)')
        item_nos = []

        for idx, item_code in enumerate(order_item_code):
            try:
                order_id, order_product_no = manipulate_input_order_code(item_code)
                item_nos.append(order_product_no)

                if not OrderProduct.objects.filter(ono=order_id, no=order_product_no).exists():
                    raise serializers.ValidationError(
                        f'[order_item_code[{idx}]] is not found. (parameter.order_item_code[{idx}])')

            except Exception:
                raise serializers.ValidationError(
                    f'[order_item_code[{idx}]] is invalid. (parameter.order_item_code[{idx}])')

        return item_nos

    @staticmethod
    def validate_process_status(process_status):
        if process_status not in CONST_BASE_PROCESS_STATUS.keys():
            raise serializers.ValidationError('[process_status] is invalid. (parameter.process_status)')

        return CONST_BASE_PROCESS_STATUS.get(process_status, '')

    @extend_schema_field({'type': "string", 'example': 'F'})
    def get_purchase_confirmation(self, instance):
        return 'T' if instance.date1 != 0 else 'F'

    @extend_schema_field({'type': "string", 'example': 'F'})
    def get_show_shipping_address(self, instance):
        return 'T' if instance.r_name else 'F'

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['purchase_confirmation'] = 'T' if instance.date1 != 0 else 'F'
        data['process_status'] = CONST_BASE_PROCESS_STATUS_REVERSE.get(instance.status, '')
        return data

    class Meta:
        model = OrderProduct
        fields = [
            "process_status", "purchase_confirmation", "collect_points", "show_shipping_address",
            "order_item_code",
        ]


class OrderBulkUpdateSerializer(BaseModelSerializer):
    order_id = serializers.CharField(source='ono', help_text="Order ID")
    process_status = serializers.CharField(source='status', help_text="Process status")
    purchase_confirmation = serializers.SerializerMethodField(
        default='F', help_text="Whether the purchase is confirmed")
    collect_points = serializers.CharField(read_only=True, default='F', help_text="Whether to collect points")
    show_shipping_address = serializers.SerializerMethodField(
        default='F', help_text="Whether to show the shipping address")
    order_item_code = CustomListSerializer(
        inp_field='order_item_code', child=CustomCharField(inp_field='order_item_code'), required=True,
        allow_null=False, allow_empty=False,
        error_messages={'empty': '[order_item_code] cannot empty. parameter.order_item_code'},
        help_text="Order item code")

    @staticmethod
    def validate_order_id(order_id):
        if not OrderProduct.objects.filter(ono=order_id).exists():
            raise serializers.ValidationError('[order_id] is invalid. (parameter.order_id)')

        return order_id

    def validate(self, data):
        order_item_code = data.get('order_item_code')
        if order_item_code is []:
            raise serializers.ValidationError(
                {'order_item_code': '[order_item_code] is required. (parameter.order_item_code)'})

        item_codes = []

        for idx, item_code in enumerate(order_item_code):
            try:
                order_id, order_product_no = manipulate_input_order_code(item_code)
                item_codes.append(order_product_no)

                if not OrderProduct.objects.filter(ono=order_id, no=order_product_no).exists():
                    raise serializers.ValidationError(
                        {'order_item_code': f'[order_item_code[{idx}]] is not found. '
                                            f'(parameter.order_item_code[{idx}])'})

            except Exception:
                raise serializers.ValidationError(
                    {'order_item_code': f'[order_item_code[{idx}]] is invalid. (parameter.order_item_code[{idx}])'})

        data['order_item_code'] = item_codes

        return data

    @staticmethod
    def validate_process_status(process_status):
        if process_status not in CONST_BASE_PROCESS_STATUS.keys():
            raise serializers.ValidationError('[process_status] is invalid. (parameter.process_status)')

        return CONST_BASE_PROCESS_STATUS.get(process_status, '')

    @extend_schema_field({'type': "string", 'example': 'F'})
    def get_purchase_confirmation(self, instance):
        return 'T' if instance.date1 != 0 else 'F'

    @extend_schema_field({'type': "string", 'example': 'F'})
    def get_show_shipping_address(self, instance):
        return 'T' if instance.r_name else 'F'

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['purchase_confirmation'] = 'T' if instance.date1 != 0 else 'F'
        data['process_status'] = CONST_BASE_PROCESS_STATUS_REVERSE.get(instance.status, '')
        return data

    class Meta:
        model = OrderProduct
        fields = [
            "order_id", "process_status", "purchase_confirmation", "collect_points", "show_shipping_address",
            "order_item_code",
        ]


class OrderRetrieveUpdateSerializer(OrderBulkUpdateSerializer):
    order_item_code = serializers.SerializerMethodField()

    @extend_schema_field({'type': "string"})
    def get_order_item_code(self, obj):
        return f"{obj.ono}-{obj.no:02d}"

    class Meta:
        model = OrderProduct
        fields = [
            "order_id", "process_status", "purchase_confirmation", "collect_points", "show_shipping_address",
            "order_item_code",
        ]
