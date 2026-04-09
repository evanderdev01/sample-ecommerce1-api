from django.db.models import Subquery, OuterRef, IntegerField
from django.db.models.functions import Cast
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from customers.models import CustomerConsultation
from orders.models.orders_models import OrderPayment, OrderProduct, OrderProductLog
from datetime import datetime, timezone, timedelta

from orders.serializers.orders_items_serializers import OrderItemSerializer
from orders.utils.constant import CONST_BASE_PAYMENT_METHOD_REVERSE
from products.models.products_filed_models import ProductFiled
from products.models.products_models import Product, ProductGift
from shipping.models import DeliveryUrl, ProductDeliverySet
from utils.base_serializer import BaseModelSerializer


class RefundSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(default=1, required=False, allow_null=True)
    member_id = serializers.SerializerMethodField()
    member_email = serializers.SerializerMethodField()
    buyer_email = serializers.SerializerMethodField()
    order_date = serializers.SerializerMethodField()
    accepted_refund_date = serializers.SerializerMethodField()
    refund_date = serializers.SerializerMethodField()
    order_id = serializers.SerializerMethodField()
    refund_code = serializers.SerializerMethodField()
    order_item_code = serializers.SerializerMethodField()
    quantity = serializers.SerializerMethodField()
    actual_refund_amount = serializers.SerializerMethodField()
    used_points = serializers.SerializerMethodField()
    used_credits = serializers.SerializerMethodField()
    currency = serializers.CharField(default='KRW', required=False, allow_null=True)
    payment_methods = serializers.SerializerMethodField()
    refund_payment_methods = serializers.SerializerMethodField()
    payment_gateway_cancel_statuses = serializers.SerializerMethodField()
    payment_gateway_cancel_dates = serializers.SerializerMethodField()
    status = serializers.CharField(default="T", allow_null=True)
    refund_methods = serializers.SerializerMethodField()
    refund_bank_name = serializers.CharField(source="bank", required=False, allow_null=True)
    refund_bank_account_no = serializers.CharField(source="bank_name", required=False, allow_null=True)
    refund_bank_account_holder = serializers.CharField(source="bank_account", required=False, allow_null=True)
    include_tax = serializers.CharField(default="T", allow_null=True)
    tax = serializers.SerializerMethodField()

    def __init__(self, *args, **kwargs):
        fields = kwargs.pop("fields", None)
        super().__init__(*args, **kwargs)

        self.orders = self.context.get('orders', {})

        if fields:
            allowed = set(fields)
            existing = set(self.fields.keys())
            for field_name in existing - allowed:
                self.fields.pop(field_name)

    # def validate(self, data):
    #     filtered_payments = OrderPayment.objects.exclude(pno2='@@').filter(amount__lt=0)
    #     if not filtered_payments.exists():
    #         raise raise_custom_error({"error": {"code": 404, "message":"No valid refunds found"}}, 404)

    #     self.orders = {payment.ono: Order.objects.get(ono=payment.ono) for payment in filtered_payments}
    #     self.filtered_payments = filtered_payments

    #     return data

    @extend_schema_field({'type': 'string', 'example': 1})
    def get_member_id(self, obj):
        return self.orders[obj.ono].member_id

    @extend_schema_field({'type': 'string', 'example': None})
    def get_member_email(self, obj):
        return self.orders[obj.ono].buyer_email

    @extend_schema_field({'type': 'string', 'example': None})
    def get_buyer_email(self, obj):
        return self.orders[obj.ono].buyer_email

    def get_order_date(self, obj):
        date1 = self.orders[obj.ono].date1
        return self._format_unix_timestamp(date1)
    
    def get_accepted_refund_date(self, obj):
        return self._format_unix_timestamp(obj.reg_date)

    def get_refund_date(self, obj):
        return self._format_unix_timestamp(obj.confirm_date)

    @staticmethod
    def _format_unix_timestamp(timestamp):
        # Convert the Unix timestamp to a datetime object
        dt = datetime.fromtimestamp(timestamp, tz=timezone(timedelta(hours=9)))
        # Format the datetime object as a string
        return dt.strftime('%Y-%m-%dT%H:%M:%S%z')

    @extend_schema_field({'type': 'string', 'example': "20240702-4TXXK"})
    def get_order_id(self, obj):
        return obj.ono

    @extend_schema_field({'type': 'string', 'example': "C20240702-4TXXK"})
    def get_refund_code(self, obj):
        return f"C{obj.ono}"

    @extend_schema_field({'type': 'string', 'example': "20240702-4TXXK-01"})
    def get_order_item_code(self, obj):
        order_item_codes = []
        if obj.pno2:
            item_nos = obj.pno2.strip('@').split('@')
            order_item_codes = [f"{obj.ono}-{item_no}" for item_no in item_nos]
        return order_item_codes
    
    def get_quantity(self, obj):
        item_nos = self.get_order_item_code(obj)
        total_quantity = 0
        for item_no in item_nos:
            order_id, no = item_no.rsplit('-', 1)
            try:
                order_product = OrderProduct.objects.get(ono=order_id, no=no)
                total_quantity += order_product.buy_ea
            except OrderProduct.DoesNotExist:
                continue
        return total_quantity

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_actual_refund_amount(self, obj):
        amount = obj.amount * -1  
        return f"{amount:.2f}"

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_used_points(self, obj):
        # return obj.milage_prc
        return f"{obj.milage_prc:.2f}"

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_used_credits(self, obj):
        return f"{obj.emoney_prc:.2f}"   
    
    def get_payment_methods(self, obj):
        payment_methods = []

        order = self.orders.get(obj.ono)
        if not order:
            return payment_methods  # or handle the missing order case appropriately

        try:
            pay_type_int = int(order.pay_type)
            pay_type_str = CONST_BASE_PAYMENT_METHOD_REVERSE.get(pay_type_int)
        except ValueError:
            pay_type_str = None

        if pay_type_str:
            payment_methods.append(pay_type_str)

        if order.emoney_prc != 0.0:
            payment_methods.append('deposit')

        if order.milage_prc != 0.0:
            payment_methods.append('point')

        if not payment_methods:
            payment_methods.append('etc')
            
        return payment_methods

    @extend_schema_field({'type': 'string', 'format': 'binary', 'example': None})
    def get_refund_payment_methods(self, obj):
        payment_methods = []

        pay_type_str = CONST_BASE_PAYMENT_METHOD_REVERSE.get(obj.pay_type)
        if pay_type_str:
            payment_methods.append(pay_type_str)

        if obj.emoney_prc != 0.0:
            payment_methods.append('deposit')

        if obj.milage_prc != 0.0:
            payment_methods.append('point')

        return payment_methods

    @extend_schema_field(
        {'type': 'string', 'format': 'binary', 'example': [{"payment_method": None, "cancel_status": None}]})
    def get_payment_gateway_cancel_statuses(self, obj):
        return [
            {
                "payment_method": None,
                "cancel_status": None
            }
        ]

    @extend_schema_field(
        {'type': 'string', 'format': 'binary', 'example': [{"payment_method": None, "cancel_date": None}]})
    def get_payment_gateway_cancel_dates(self, obj):
        return [
            {
                "payment_method": None,
                "cancel_date": None
            } 
        ]

    @extend_schema_field({'type': 'string', 'format': 'binary', 'example': None})
    def get_refund_methods(self, obj):
        payment_methods = []

        pay_type_str = CONST_BASE_PAYMENT_METHOD_REVERSE.get(obj.pay_type)
        if pay_type_str:
            payment_methods.append(f"{pay_type_str} refund")

        if obj.emoney_prc != 0.0:
            payment_methods.append('deposit refund')

        if obj.milage_prc != 0.0:
            payment_methods.append('point refund')

        return payment_methods

    @extend_schema_field({'type': 'string', 'format': 'binary', 'example': None})
    def get_tax(self, obj):
        return [
        ]
    
    class Meta:
        model = OrderPayment
        fields = [
            'shop_no', 'member_id', 'member_email', 'buyer_email', 'order_date', 'accepted_refund_date', 
            'refund_date', 'order_id', 'refund_code', 'order_item_code', 'quantity', 'actual_refund_amount', 
            'used_points', 'used_credits', 'currency', 'payment_methods', 'refund_payment_methods', 
            'payment_gateway_cancel_statuses', 'payment_gateway_cancel_dates', 'status', 'refund_methods', 
            'refund_bank_name', 'refund_bank_account_no', 'refund_bank_account_holder', 'include_tax', 'tax'
        ]


class RefundRetrieveSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(default=1, required=False, allow_null=True)
    order_id = serializers.SerializerMethodField()
    refund_code = serializers.SerializerMethodField()
    currency = serializers.CharField(default='KRW', required=False, allow_null=True)
    accepted_refund_date = serializers.SerializerMethodField()
    refund_date = serializers.SerializerMethodField()
    status = serializers.CharField(default="T", allow_null=True)
    refund_point = serializers.SerializerMethodField()
    refund_credit = serializers.SerializerMethodField()
    refund_naver_point = serializers.SerializerMethodField()
    refund_naver_cash = serializers.SerializerMethodField()
    refund_amount = serializers.SerializerMethodField()
    product_price = serializers.SerializerMethodField()
    shipping_fee = serializers.SerializerMethodField()
    refund_shipping_fee = serializers.SerializerMethodField()
    refund_regional_surcharge = serializers.SerializerMethodField()
    return_shipping_fee = serializers.SerializerMethodField()
    return_regional_surcharge = serializers.SerializerMethodField()
    additional_shipping_fee = serializers.SerializerMethodField()
    international_shipping_insurance = serializers.SerializerMethodField()
    international_shipping_additional_fee = serializers.SerializerMethodField()
    shipping_fee_discount_amount = serializers.SerializerMethodField()
    cod_fees = serializers.SerializerMethodField()
    product_discount_amount = serializers.SerializerMethodField()
    member_group_discount_amount = serializers.SerializerMethodField()
    app_item_discount_amount = serializers.SerializerMethodField()
    app_discount_amount = serializers.SerializerMethodField()
    coupon_discount_amount = serializers.SerializerMethodField()
    product_bundle_discount_amount = serializers.SerializerMethodField()
    points_spent_amount = serializers.SerializerMethodField()
    credits_spent_amount = serializers.SerializerMethodField()
    naver_point = serializers.SerializerMethodField()
    naver_cash = serializers.SerializerMethodField()
    additional_product_amount = serializers.SerializerMethodField()
    manually_input_amount = serializers.SerializerMethodField()
    changed_refund_amount = serializers.SerializerMethodField()
    refund_bank_name = serializers.SerializerMethodField(required=False, allow_null=True)
    refund_bank_account_no = serializers.SerializerMethodField(required=False, allow_null=True)
    refund_bank_account_holder = serializers.SerializerMethodField(required=False, allow_null=True)
    refund_manager = serializers.SerializerMethodField()
    refund_reason = serializers.SerializerMethodField()
    refund_methods = serializers.SerializerMethodField()
    send_sms = serializers.CharField(default="T", allow_null=True)
    send_mail = serializers.CharField(default="T", allow_null=True)
    payment_methods = serializers.SerializerMethodField()
    refund_payment_methods = serializers.SerializerMethodField()
    include_tax = serializers.CharField(default="T", allow_null=True)
    tax = serializers.SerializerMethodField()
    items = serializers.SerializerMethodField(help_text="List of items in the refund")

    def __init__(self, *args, **kwargs):
        fields = kwargs.pop("fields", [])
        embed = kwargs.pop("embed", [])

        if fields:
            for item in dict(self.fields):
                if item not in fields and item in [
                    'shop_no', 'order_id', 'refund_code', 'currency', 'accepted_refund_date',
                    'refund_date', 'status', 'refund_point', 'refund_credit', 'refund_naver_point',
                    'refund_naver_cash', 'refund_amount', 'product_price', 'shipping_fee',
                    'refund_shipping_fee', 'refund_regional_surcharge', 'return_shipping_fee',
                    'return_regional_surcharge', 'additional_shipping_fee', 'international_shipping_insurance',
                    'international_shipping_additional_fee', 'shipping_fee_discount_amount', 'cod_fees',
                    'product_discount_amount', 'member_group_discount_amount', 'app_item_discount_amount',
                    'app_discount_amount', 'coupon_discount_amount', 'product_bundle_discount_amount',
                    'points_spent_amount', 'credits_spent_amount', 'naver_point', 'naver_cash',
                    'additional_product_amount', 'manually_input_amount', 'changed_refund_amount',
                    'refund_bank_name', 'refund_bank_account_no', 'refund_bank_account_holder',
                    'refund_manager', 'refund_reason', 'refund_methods', 'send_sms', 'send_mail',
                    'payment_methods', 'refund_payment_methods', 'include_tax', 'tax'
                ]:
                    self.fields.pop(item)

        # for item in dict(self.fields):
        #     if 'items' not in embed:
        #         self.fields.pop(item)

        super().__init__(*args, **kwargs)
        self.order = self.context.get('order', {})
        self.payments = self.context.get('payments', [])

    def get_order_id(self, obj):
        return self.payments[0].ono

    def get_refund_code(self, obj):
        return f"C{self.payments[0].ono}"

    def get_accepted_refund_date(self, obj):
        return self._format_unix_timestamp(min(payment.reg_date for payment in self.payments))

    def get_refund_date(self, obj):
        return self._format_unix_timestamp(max(payment.confirm_date for payment in self.payments))
    
    def _format_unix_timestamp(self, timestamp):
        dt = datetime.fromtimestamp(timestamp, tz=timezone(timedelta(hours=9)))
        return dt.strftime('%Y-%m-%dT%H:%M:%S%z')

    def get_refund_point(self, obj):
        return f"{sum(payment.milage_prc for payment in self.payments):.2f}"

    def get_refund_credit(self, obj):
        return f"{sum(payment.emoney_prc for payment in self.payments):.2f}"

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_refund_naver_point(self, obj):
        return "0.00"

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_refund_naver_cash(self, obj):
        return "0.00"

    def get_refund_amount(self, obj):
        return f"{sum(payment.amount for payment in self.payments) * -1:.2f}"

    @extend_schema_field({'type': 'string', 'example': "15110.00"})
    def get_product_price(self, obj):
        return "15110.00"

    def get_shipping_fee(self, obj):
        order = self.context.get('order')
        if order:
            return f"{order.dlv_prc:.2f}"
        return "0.00"
    
    def get_refund_shipping_fee(self, obj):
        total_dlv_prc = sum(
            payment.dlv_prc for payment in self.payments if payment.type == "1" and payment.stat == "2"
        )
        if total_dlv_prc == 0:
            return "0.00"
        return f"{total_dlv_prc * -1:.2f}"

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_refund_regional_surcharge(self, obj):
        return "0.00"

    def get_return_shipping_fee(self, obj):
        return f"{sum(payment.ex_dlv_prc for payment in self.payments):.2f}"

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_return_regional_surcharge(self, obj):
        return "0.00"

    def get_additional_shipping_fee(self, obj):
        total_additional_shipping_fee = sum(payment.add_dlv_prc for payment in self.payments)
        if total_additional_shipping_fee == 0:
            return "0.00"
        return f"{total_additional_shipping_fee * -1:.2f}"

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_international_shipping_insurance(self, obj):
        return "0.00"

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_international_shipping_additional_fee(self, obj):
        return "0.00"

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_shipping_fee_discount_amount(self, obj):
        return "0.00"

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_cod_fees(self, obj):
        return "0.00"

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_product_discount_amount(self, obj):
        return "0.00"

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_member_group_discount_amount(self, obj):
        return "0.00"

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_app_item_discount_amount(self, obj):
        return "0.00"

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_app_discount_amount(self, obj):
        return "0.00"

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_coupon_discount_amount(self, obj):
        return "0.00"

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_product_bundle_discount_amount(self, obj):
        return "0.00"

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_points_spent_amount(self, obj):
        return "0.00"

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_credits_spent_amount(self, obj):
        return "0.00"

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_naver_point(self, obj):
        return "0.00"

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_naver_cash(self, obj):
        return "0.00"

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_additional_product_amount(self, obj):
        return "0.00"

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_manually_input_amount(self, obj):
        return "0.00"

    @extend_schema_field({'type': 'string', 'example': "0.00"})
    def get_changed_refund_amount(self, obj):
        return "0.00"
    
    @extend_schema_field({'type': 'string', 'example': "Kookmin Bank"})
    def get_refund_bank_name(self, obj):
        for payment in self.payments:
            if payment.bank:
                return payment.bank
        return ""

    @extend_schema_field({'type': 'string', 'example': "1234567890"})
    def get_refund_bank_account_no(self, obj):
        for payment in self.payments:
            if payment.bank_account:
                return payment.bank_account
        return ""

    @extend_schema_field({'type': 'string', 'example': "John Doe"})
    def get_refund_bank_account_holder(self, obj):
        for payment in self.payments:
            if payment.bank_name:
                return payment.bank_name
        return ""

    @extend_schema_field({'type': 'string', 'example': "admin"})
    def get_refund_manager(self, obj):
        return self.payments[0].reg_id

    def get_refund_reason(self, obj):
        return self.payments[0].comment

    def get_refund_methods(self, obj):
        payment_methods = []
        for payment in self.payments:
            pay_type_str = CONST_BASE_PAYMENT_METHOD_REVERSE.get(int(payment.pay_type))
            if pay_type_str:
                payment_methods.append(f"{pay_type_str} refund")

            if payment.emoney_prc != 0.0:
                payment_methods.append('deposit refund')

            if payment.milage_prc != 0.0:
                payment_methods.append('point refund')

        unique_payment_methods = list(set(payment_methods))

        return unique_payment_methods

    def get_payment_methods(self, obj):
        order = self.context.get('orders')
        payment_methods = []

        if not order:
            return payment_methods

        try:
            pay_type_int = int(order.pay_type)
            pay_type_str = CONST_BASE_PAYMENT_METHOD_REVERSE.get(pay_type_int)
        except ValueError:
            pay_type_str = None

        if pay_type_str:
            payment_methods.append(pay_type_str)

        if order.emoney_prc != 0.0:
            payment_methods.append('deposit')

        if order.milage_prc != 0.0:
            payment_methods.append('point')

        if not payment_methods:
            payment_methods.append('etc')

        unique_payment_methods = list(set(payment_methods))

        return unique_payment_methods

    def get_refund_payment_methods(self, obj):
        payment_methods = []
        for payment in self.payments:
            pay_type_str = CONST_BASE_PAYMENT_METHOD_REVERSE.get(int(payment.pay_type))
            if pay_type_str:
                payment_methods.append(pay_type_str)

            if payment.emoney_prc != 0.0:
                payment_methods.append('deposit')

            if payment.milage_prc != 0.0:
                payment_methods.append('point')

        unique_payment_methods = list(set(payment_methods))

        return unique_payment_methods

    @extend_schema_field({'type': 'string', 'example': []})
    def get_tax(self, obj):
        return []

    @extend_schema_field({'type': 'string', 'example': []})
    def get_items(self, obj):
        order_id = self.payments[0].ono
        items = []
        for payment in self.payments:
            item_nos = payment.pno2.strip('@').split('@')
            items.extend(item_nos)
        order_items = OrderProduct.objects.only('no', 'ono', 'pno', 'complex_no').filter(
            ono=order_id, pno__in=items).values('no', 'pno', 'complex_no', 'dlv_no')

        products = [item['pno'] for item in order_items]
        order_products_no = [item['no'] for item in order_items]
        erp_complex = [item['complex_no'] for item in order_items]
        dlv_nos = [item['dlv_no'] for item in order_items]

        products_mapping = Product.objects.filter(no__in=products).values()
        delivery_set_nos = [item['delivery_set'] for item in products_mapping]

        products_mapping = {product['no']: product for product in products_mapping}

        order_payment_mapping = OrderPayment.objects.filter(
            ono=order_id, stat__in=[1, 2], type=1).values(
            'no', 'ono', 'bank', 'bank_account', 'bank_name', 'reason').first()

        # variants = ErpComplexOption.objects.filter(complex_no__in=erp_complex).values('complex_no', 'barcode')
        # variants_mapping = {variant['complex_no']: variant['barcode'] for variant in variants}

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
            ono=order_id).values('ono', 'content').first()

        order_items = OrderProduct.objects.filter(ono=order_id, pno__in=items)

        serializer = OrderItemSerializer(
            order_items, many=True, fields=None,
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
                # 'product_option_mapping': product_option_mapping,
            })

        return serializer.data

    class Meta:
        model = OrderPayment
        fields = [
            'shop_no', 'order_id', 'refund_code', 'currency', 'accepted_refund_date', 
            'refund_date', 'status', 'refund_point', 'refund_credit', 'refund_naver_point', 
            'refund_naver_cash', 'refund_amount', 'product_price', 'shipping_fee', 
            'refund_shipping_fee', 'refund_regional_surcharge', 'return_shipping_fee', 
            'return_regional_surcharge', 'additional_shipping_fee', 'international_shipping_insurance', 
            'international_shipping_additional_fee', 'shipping_fee_discount_amount', 'cod_fees', 
            'product_discount_amount', 'member_group_discount_amount', 'app_item_discount_amount', 
            'app_discount_amount', 'coupon_discount_amount', 'product_bundle_discount_amount', 
            'points_spent_amount', 'credits_spent_amount', 'naver_point', 'naver_cash', 
            'additional_product_amount', 'manually_input_amount', 'changed_refund_amount', 
            'refund_bank_name', 'refund_bank_account_no', 'refund_bank_account_holder', 
            'refund_manager', 'refund_reason', 'refund_methods', 'send_sms', 'send_mail', 
            'payment_methods', 'refund_payment_methods', 'include_tax', 'tax', 'items'
        ]
