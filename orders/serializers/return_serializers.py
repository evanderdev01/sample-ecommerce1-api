import time
from django.db.models import Subquery, OuterRef, IntegerField
from django.db.models.functions import Cast
from rest_framework import serializers
from orders.models.orders_models import Order, OrderPayment, OrderProduct, OrderProductLog, OrderStatLog
# from products.models.products_variants_models import ErpComplexOption
# from products.models.products_options_models import ProductOptionItem
from customers.models import CustomerConsultation
from rest_framework.exceptions import NotFound
from drf_spectacular.utils import extend_schema_field
from products.models.products_models import Product, ProductGift
from products.models.products_filed_models import ProductFiled
from shipping.models import DeliveryUrl, ProductDeliverySet
from orders.serializers.orders_items_serializers import OrderItemSerializer
from utils.custom_vaildation_error import raise_custom_error
from utils.base_serializer import (
    BaseModelSerializer, CustomFloatField, BaseSerializer, CustomBooleanField
)
from orders.utils.constant import CONST_MAPPING_CLAIM_REASON_TYPE, CONST_BASE_PAYMENT_METHOD_REVERSE


class ReturnSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(read_only=True, default=1, help_text="Shop number")
    order_id = serializers.SerializerMethodField(help_text="Order number")
    claim_code = serializers.CharField(help_text="Claim code")
    claim_reason_type = serializers.SerializerMethodField(help_text="Reason for return")
    claim_reason = serializers.SerializerMethodField(help_text="Reason for return")
    claim_due_date = serializers.DateField(default=None, help_text="Claim due date")
    return_address = serializers.SerializerMethodField(help_text="Receiver details")
    # reshipping_detail = serializers.SerializerMethodField(help_text="Reshipping details")
    pickup = serializers.SerializerMethodField(help_text="Pickup details")
    # additional_payment = serializers.SerializerMethodField(help_text="Additional payment details")
    return_invoice_no = serializers.CharField(allow_blank=True, default=None, help_text="Return invoice number")
    return_shipping_company_name = serializers.CharField(allow_blank=True, default=None, help_text="Return shipping company name")
    pickup_request_state = serializers.SerializerMethodField(help_text="Return collecting status")
    refund_methods = serializers.SerializerMethodField(help_text="Refund methods")
    refund_reason = serializers.CharField(  # Not implemented
        read_only=True, default="", help_text="Reason for refund")
    order_price_amount = serializers.SerializerMethodField(help_text="Order price amount")
    refund_amounts = serializers.SerializerMethodField(help_text="Refund amounts")
    shipping_fee = serializers.SerializerMethodField(help_text="Shipping fee")
    refund_shipping_fee = serializers.SerializerMethodField(help_text="Refund shipping fee")
    refund_regional_surcharge = CustomFloatField(inp_field="refund_regional_surcharge", default=0, help_text="Regional surcharge")
    return_ship_type = serializers.SerializerMethodField(help_text="Return shipping type")
    return_shipping_fee = serializers.SerializerMethodField(help_text="Return shipping fee")
    return_shipping_fee_detail = serializers.SerializerMethodField(help_text="Return shipping fee detail")
    return_regional_surcharge = CustomFloatField(inp_field="return_regional_surcharge", default=0, help_text="Regional surcharge")
    return_regional_surcharge_detail = serializers.ListField(child=serializers.DictField(), default=[], help_text="Regional surcharge detail")
    additional_shipping_fee = serializers.SerializerMethodField(help_text="Additional shipping fee")
    international_shipping_insurance = CustomFloatField(inp_field="return_regional_surcharge", default=0, help_text="international shipping insurance")
    international_shipping_additional_fee =CustomFloatField(inp_field="return_regional_surcharge", default=0, help_text="international shipping additional fee")
    defer_commission = CustomFloatField(inp_field='defer_commission', default=0, help_text="Defer commission")
    partner_discount_amount = CustomFloatField(
        inp_field='partner_discount_amount', default=0, help_text="Partner discount amount")
    add_discount_amount = CustomFloatField(
        inp_field='add_discount_amount', default=0, help_text="Additional discount amount")
    member_grade_discount_amount = CustomFloatField(
        inp_field='member_grade_discount_amount', default=0, help_text="Member grade discount amount")
    shipping_discount_amount = CustomFloatField(
        inp_field='shipping_discount_amount', default=0, help_text="Shipping discount amount")
    coupon_discount_amount = CustomFloatField(
        inp_field='coupon_discount_amount', default=0, help_text="Coupon discount amount")
    point_used = serializers.SerializerMethodField(help_text="Point used")
    credit_used = serializers.SerializerMethodField(help_text="Credit used")
    undone = serializers.SerializerMethodField(help_text="""Undo T: Yes , F: No""")    
    undone_reason_type = serializers.CharField(  # not implemented
        read_only=True, default=None, help_text="Reason for undoing")    
    undone_reason = serializers.CharField(  # not implemented
        read_only=True, default=None, help_text="Reason for undoing (Details)")    
    expose_order_detail = serializers.CharField(  # not implemented
        read_only=True, default=None, help_text="display reason in order details")
    exposed_undone_reason = serializers.CharField(  # not implemented
        read_only=True, default=None, help_text="Reason for undoing (Storefront)")
    items = serializers.SerializerMethodField(help_text="Exchange items")
    include_tax = serializers.SerializerMethodField(help_text="Include tax")
    tax = serializers.SerializerMethodField(help_text="Tax")
    # exchanged_items = serializers.SerializerMethodField(help_text="Exchanged items")
    carrier_id = serializers.CharField(allow_blank=True, default=None, help_text="Shipping carrier ID")
    return_invoice_success = serializers.CharField(allow_blank=True, default=None, help_text="Return invoice successfully processed")
    return_invoice_fail_reason = serializers.CharField(allow_blank=True, default=None, help_text="Return invoice fail reason")

    def __init__(self, *args, **kwargs):
        fields = kwargs.pop('fields', None)
        super().__init__(*args, **kwargs)
        if fields is not None:
            allowed = set(fields)
            existing = set(self.fields.keys())
            for field_name in existing - allowed:
                self.fields.pop(field_name)
    
    @extend_schema_field({'type': 'string'})
    def get_order_id(self, obj):
        return self.context['order'].ono

    # @extend_schema_field({'type': 'string'})
    # def get_claim_code(self, obj):
    #     return f"B{self.order.ono}"
    
    @extend_schema_field({'type': 'string'})
    def get_claim_reason(self, obj):
        return_related_items = self.context['related_return_items'].filter(
            status__in=['RETURN_COLLECTING', 'RETURN_COLLECT_DONE', 'RETURN_DONE']
        )
        exchange_done_item_nos = [str(item.no) for item in return_related_items]
        most_recent_reason = None
        most_recent_date = None
        comment = None

        for payment in self.context["order_payments"]:
            # Parse pno2 field to get item numbers
            payment_item_nos = payment.pno2.strip('@').split('@')

            # Check if any of the exchange_done_item_nos are in payment_item_nos
            if any(item_no in payment_item_nos for item_no in exchange_done_item_nos):
                if most_recent_date is None or payment.reg_date > most_recent_date:
                    comment = payment.comment

        # Use the most recent reason to get the claim reason type
        
        return comment

    @extend_schema_field({'type': 'string'})
    def get_claim_reason_type(self, obj):
        return_related_items = self.context["related_return_items"].filter(
            status__in=['RETURN_COLLECTING', 'RETURN_COLLECT_DONE', 'RETURN_DONE']
        )
        exchange_done_item_nos = [str(item.no) for item in return_related_items]
        most_recent_reason = None
        most_recent_date = None

        for payment in self.context["order_payments"]:
            # Parse pno2 field to get item numbers
            payment_item_nos = payment.pno2.strip('@').split('@')

            # Check if any of the exchange_done_item_nos are in payment_item_nos
            if any(item_no in payment_item_nos for item_no in exchange_done_item_nos):
                if most_recent_date is None or payment.reg_date > most_recent_date:
                    most_recent_reason = payment.reason
                    most_recent_date = payment.reg_date

        # Use the most recent reason to get the claim reason type
        if most_recent_reason:
            return CONST_MAPPING_CLAIM_REASON_TYPE.get(most_recent_reason, 'I')
        
        return 'I'

    @extend_schema_field({
        'type': 'object',
        'properties': {
            'name': {'type': 'string'},
            'phone': {'type': 'string'},
            'cellphone': {'type': 'string'},
            'zipcode': {'type': 'string'},
            'address': {'type': 'string'},
            'shipping_message': {'type': 'string'},
        }
    })    
    def get_return_address(self, obj):
        return_related_items = self.context["related_return_items"].filter(
            status__in=['RETURN_COLLECTING', 'RETURN_COLLECT_DONE', 'RETURN_DONE']
        )
        order = self.context["order"]
        items = [
            {
                "order_item_code": f"{order.ono}-{item.no}",
                "quantity": item.buy_ea
            }
            for item in return_related_items
        ]
        return {
            "zipcode": order.addressee_zip,
            "address1": order.addressee_addr1,
            "address2": order.addressee_addr2,
            "items": items
        }

    # @extend_schema_field({
    #     'type': 'object',
    #     'properties': {
    #         'name': {'type': 'string'},
    #         'phone': {'type': 'string'},
    #         'cellphone': {'type': 'string'},
    #         'zipcode': {'type': 'string'},
    #         'address': {'type': 'string'},
    #         'shipping_message': {'type': 'string'},
    #     }
    # })
    # def get_reshipping_detail(self, obj):
    #     return {
    #         "name": self.order.addressee_name,
    #         "phone": self.order.addressee_phone,
    #         "cellphone": self.order.addressee_cell,
    #         "zipcode": self.order.addressee_zip,
    #         "address": self.order.addressee_addr1 + self.order.addressee_addr2,
    #         "shipping_message": self.order.dlv_memo,
    #     }

    @extend_schema_field({
        'type': 'string', 'format': 'binary',
        'example': {
            'use_pickup': 'T',
            'same_address': 'T',
            'name': 'string',
            'phone': 'string',
            'cellphone': 'string',
            'zipcode': 'string',
            'address': 'string',
        }
    })
    def get_pickup(self, obj):
        order = self.context["order"]
        addr1 = order.addressee_addr1 if order.addressee_addr1 else ''
        addr2 = order.addressee_addr2 if order.addressee_addr2 else ''
        return {
            "use_pickup": "T",
            "same_address": "T",
            "name": order.addressee_name,
            "phone": order.addressee_phone,
            "cellphone": order.addressee_cell,
            "zipcode": order.addressee_zip,
            "address": addr1 + "" + addr2,
        }

    @extend_schema_field({'type': 'string', 'example': 'T'})
    def get_pickup_request_state(self, obj):
        return 'T'

    # def get_additional_payment(self, obj):
    #     payments = self.filtered_order_payments

    #     if len(payments) == 1:
    #         payment = payments.first()
    #         return {
    #             "payment_amount": payment.amount,
    #             "payment_method": CONST_BASE_PAYMENT_METHOD_REVERSE.get(payment.pay_type, 'etc'),
    #             "billing_name": self.order.buyer_name,
    #             "bank_name": payment.bank,
    #             "bank_accout_no": payment.bank_account,
    #             "bank_account_owner_name": payment.bank_name,
    #             "order_price_amount": payment.amount,
    #             "shipping_fee": payment.dlv_prc,
    #             "additional_shipping_fee": payment.add_dlv_prc,
    #             "postpay_commission": "0.00",
    #             "commission": "0.00",
    #             "credit_spent_amount": payment.repay_emoney,
    #             "point_spent_amount": payment.milage_prc,
    #             "tax": self.get_tax_details(payment)
    #         }

    #     payment_amount = 0
    #     order_price_amount = 0
    #     shipping_fee = 0
    #     additional_shipping_fee = 0
    #     credit_spent_amount = 0
    #     point_spent_amount = 0
    #     taxes = []

    #     for payment in payments:
    #         payment_amount += payment.amount
    #         order_price_amount += payment.amount
    #         shipping_fee += payment.dlv_prc
    #         additional_shipping_fee += payment.add_dlv_prc
    #         credit_spent_amount += payment.repay_emoney
    #         point_spent_amount += payment.milage_prc
    #         taxes.extend(self.get_tax_details(payment))

    #     return {
    #         "payment_amount": payment_amount,
    #         "payment_method": CONST_BASE_PAYMENT_METHOD_REVERSE.get(payments.first().pay_type, 'etc'),
    #         "billing_name": self.order.buyer_name,
    #         "bank_name": payments.first().bank,
    #         "bank_accout_no": payments.first().bank_account,
    #         "bank_account_owner_name": payments.first().bank_name,
    #         "order_price_amount": order_price_amount,
    #         "shipping_fee": shipping_fee,
    #         "additional_shipping_fee": additional_shipping_fee,
    #         "postpay_commission": "0.00",
    #         "commission": "0.00",
    #         "credit_spent_amount": credit_spent_amount,
    #         "point_spent_amount": point_spent_amount,
    #         "tax": taxes
    #     }

    @extend_schema_field({'type': 'string', 'example': []})
    def get_tax_details(self, payment):
        return []

    @extend_schema_field({'type': 'string', 'example': []})
    def get_refund_methods(self, obj):
        refund_methods = []

        for payment in self.context["valid_order_payments"]:
            # Map pay_type to a string using CONST_BASE_PAYMENT_METHOD_REVERSE
            pay_type_str = CONST_BASE_PAYMENT_METHOD_REVERSE.get(payment.pay_type, 'etc')
            refund_methods.append(pay_type_str)

        return list(set(refund_methods))
    
    @extend_schema_field({'type': 'string', 'example': '0.00'})
    def get_order_price_amount(self, obj):
        return "{:.2f}".format(self.context["order"].pay_prc)

    def get_refund_amounts(self, obj):
        refund_amounts = {}

        for payment in self.context["valid_order_payments"]:
            # Check if type is 1 and stat is 2 before adding the amount
            if payment.type == "1" and payment.stat == "2":
                # Map pay_type to a string using CONST_BASE_PAYMENT_METHOD_REVERSE
                pay_type_str = CONST_BASE_PAYMENT_METHOD_REVERSE.get(payment.pay_type, 'etc')
                if pay_type_str not in refund_amounts:
                    refund_amounts[pay_type_str] = 0.0
                refund_amounts[pay_type_str] += payment.amount

        # Include repay_milage if it's not 0.0
        if self.context["order"].repay_milage != 0.0:
            if 'points' not in refund_amounts:
                refund_amounts['points'] = 0.0
            refund_amounts['points'] += self.context["order"].repay_milage

        refund_amounts_list = [
            {'payment_method': method, 'amount': f"{abs(amount):.2f}"}
            for method, amount in refund_amounts.items()
        ]
        return refund_amounts_list

    @extend_schema_field({'type': 'string'})
    def get_shipping_fee(self, obj):
        shipping_fee = self.context["order"].dlv_prc
        return f"{shipping_fee:.2f}"
    
    @extend_schema_field({'type': 'string'})
    def get_refund_shipping_fee(self, obj):
        total_refund_shipping_fee = sum(
            payment.ex_dlv_prc for payment in self.context["order_payments"]
            if payment.type == "1" and payment.stat == "2"
        )

        if total_refund_shipping_fee == 0:
            return "0.00"
        return f"{total_refund_shipping_fee * -1:.2f}"
    
    def get_return_ship_type(self, obj):
        for payment in self.context["order_payments"] :
            if payment.ex_dlv_type == "1":
                return 'Not charge' 
        return 'Charge'

    def get_return_shipping_fee(self, obj):
        total_refund_shipping_fee = sum(
            payment.ex_dlv_prc for payment in self.context["order_payments"]
            if payment.type == "1" and payment.stat == "2"
        )

        if total_refund_shipping_fee == 0:
            return "0.00"
        return f"{total_refund_shipping_fee * -1:.2f}"
    
    def get_return_shipping_fee_detail(self, obj):
        return_shipping_fee_details = []

        for payment in self.context["valid_order_payments"]:
            # Check if type is 1 and stat is 2
            if payment.type == "1" and payment.stat == "2":
                # Parse pno2 field to get item numbers
                payment_item_nos = payment.pno2.strip('@').split('@')
                items = [f"{payment.ono}-{item_no}" for item_no in payment_item_nos]
                
                return_shipping_fee_details.append({
                    "group_no": payment.no, 
                    "return_shipping_fee": f"{payment.ex_dlv_prc:.2f}",
                    "items": items
                })

        return return_shipping_fee_details
    
    def get_additional_shipping_fee(self, obj):
        total_add_dlv_prc = sum(
            payment.add_dlv_prc for payment in self.context["valid_order_payments"]
            if payment.type == 1 and payment.stat == 2
        )
        if total_add_dlv_prc == 0:
            return "0.00"
        return f"{total_add_dlv_prc:.2f}"
    
    def get_point_used(self, obj):
        total_milage_prc = sum(
            payment.milage_prc for payment in self.context["valid_order_payments"]
            if payment.type == 1 and payment.stat == 2
        )
        if total_milage_prc == 0:
            return "0.00"
        return f"{total_milage_prc:.2f}"

    def get_credit_used(self, obj):
        total_repay_emoney = sum(
            payment.repay_emoney for payment in self.context["valid_order_payments"]
            if payment.type == 1 and payment.stat == 2
        )
        if total_repay_emoney == 0:
            return "0.00"
        return f"{total_repay_emoney:.2f}"

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_undone(self, obj):
        try:
            recent_payment = OrderPayment.objects.filter(ono=self.context["order"].ono).order_by('-no').first()
            if recent_payment.stat == 2 and recent_payment.type == 4:
                return 'T'
            return 'F'
        except:
            return 'F'
        


    @extend_schema_field({'type': 'string', 'example': None})
    def get_items(self, obj):
        # Use self.related_return_items to get the items
        order_items_queryset = self.context["related_return_items"]
        order_items = order_items_queryset.values('no', 'pno', 'complex_no', 'dlv_no')

        products = [item['pno'] for item in order_items]
        order_products_no = [item['no'] for item in order_items]
        erp_complex = [item['complex_no'] for item in order_items]
        dlv_nos = [item['dlv_no'] for item in order_items]

        products_mapping = Product.objects.filter(no__in=products).values()
        delivery_set_nos = [item['delivery_set'] for item in products_mapping]

        products_mapping = {product['no']: product for product in products_mapping}
        order_payment_mapping = OrderPayment.objects.filter(
            ono=self.context["order"].ono, stat__in=[1, 2], type=1).values(
            'ono', 'bank', 'bank_account', 'bank_name', 'reason').first()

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

        customer_consultation_mapping = CustomerConsultation.objects.filter(
            ono=self.context["order"].ono).values('ono', 'content').first()
        serializer = OrderItemSerializer(
            order_items_queryset, many=True,
            context={
                'products_mapping': products_mapping,
                'product_gifts_mapping': product_gifts_mapping,
                'product_filed_mapping': product_filed_mapping,
                'delivery_mapping': delivery_mapping,
                'order_payment_mapping': order_payment_mapping if order_payment_mapping else {},
                'customer_consultation_mapping': customer_consultation_mapping if customer_consultation_mapping else {},
                'product_delivery_mapping': product_delivery_mapping,
                'order_product_log_mapping': order_product_log_mapping,
            })

        return serializer.data

    @extend_schema_field({'type': 'string'})
    def get_include_tax(self, obj):
        return 'T'

    @extend_schema_field({'type': 'string'})
    def get_tax(self, obj):
        return [
            {
                "name": "tax",
                "amount": self.context["order"].tax
            }
        ]

    class Meta:
        model = OrderProduct
        fields = [
            "shop_no", "order_id", "claim_code", "claim_reason_type", "claim_reason", "claim_due_date",
            "return_address", "pickup", "return_invoice_no",
            "return_shipping_company_name", "pickup_request_state", "refund_methods", "refund_reason", "order_price_amount",
            "refund_amounts", "shipping_fee", "refund_shipping_fee", "refund_regional_surcharge", "return_ship_type", "return_shipping_fee", "return_shipping_fee_detail","return_regional_surcharge","return_regional_surcharge_detail", "additional_shipping_fee", "international_shipping_insurance", "international_shipping_additional_fee",
            "defer_commission", "partner_discount_amount",
            "add_discount_amount", "member_grade_discount_amount", "shipping_discount_amount",
            "coupon_discount_amount", "point_used", "credit_used", "undone", "undone_reason_type", "undone_reason",
            "expose_order_detail", "exposed_undone_reason", "items", "include_tax", "tax",
            "carrier_id", "return_invoice_success", "return_invoice_fail_reason"
        ]


class OrderReturnItemSerializer(BaseSerializer):
    order_item_code = serializers.CharField(help_text="Order item code")
    quantity = serializers.IntegerField(help_text="Quantity")
    # exchange_variant_code = serializers.CharField(allow_null=True, required=False)


class OrderReturnSerializer(BaseSerializer):
    order_id = serializers.CharField(help_text="Order Number")
    status = serializers.CharField(help_text="Return status")
    recover_inventory = serializers.CharField(required=False, allow_blank=True)
    add_memo_too = serializers.CharField(required=False, allow_blank=True)
    items = OrderReturnItemSerializer(many=True)
    same_product = serializers.CharField(required=False, allow_blank=True)

    @staticmethod
    def validate_status(status):
        if status == 'accepted':
            return 'RETURN_REQUEST'
        elif status == 'processing':
            raise serializers.ValidationError(
                "Returns cannot be completed through this API. Please contact an administrator to complete the "
                "exchange. (parameter.status)")
        elif status == 'returned':
            raise serializers.ValidationError(
                "Returns cannot be completed through this API. Please contact an administrator to complete the "
                "exchange. (parameter.status)")
        else:
            raise serializers.ValidationError(f"[Status] {status} is invalid. (parameter.status)")
            
    def validate(self, data):
        order_id = data.get('order_id')
        if not Order.objects.filter(ono=order_id).exists():
            raise serializers.ValidationError(
                {"order_id": f"[order_id] {order_id} is not found. (parameter.order_id"})

        if not isinstance(data.get('items'), list) or not data['items']:
            raise serializers.ValidationError(
                {"items": "[Items] expect to be a list of items. (parameter.items)"})

        return_items = data.get('items')

        for item in return_items:
            order_item_code = item.get('order_item_code')
            try:
                order_item_parts = order_item_code.split('-')
                if len(order_item_parts) < 2:
                    raise serializers.ValidationError(
                        {"items": f"[Order_item_code] {order_item_code} is invalid format. (parameter.items)"})

                item_order_id = '-'.join(order_item_parts[:-1])
                item_no = order_item_parts[-1]
                if item_order_id != order_id:
                    raise serializers.ValidationError(
                        {"items": f"[Order_item_code] {order_item_code} does not belong to the order {order_id}. "
                                  f"(parameter.items)"})

                order_product = OrderProduct.objects.filter(ono=order_id, no=item_no).first()
                if not order_product:
                    raise serializers.ValidationError({
                        "items": f"[Order_item_code] {order_item_code} is not found. (parameter.items"})

                # exchange_variant_code = item.get('exchange_variant_code')
                # if exchange_variant_code and not self.get_variant_code(exchange_variant_code):
                #     raise serializers.ValidationError(
                #         {"exchange_variant_code": f"Invalid exchange variant code: {exchange_variant_code}. "
                #                                   f"(parameter.exchange_variant_code)"})

                if item.get('quantity') != order_product.buy_ea:
                    raise serializers.ValidationError(
                        {"items": f"Requested quantity for order_item_code {order_item_code} does not matched with "
                                  f"the purchased quantity. (parameter.items)"})
            except (IndexError, ValueError):
                raise serializers.ValidationError(
                    {"items": f"[Order_item_code] {order_item_code} is invalid format. (parameter.items)"})
        return data

    def create(self, validated_data):
        ono = validated_data.get('order_id')
        order = Order.objects.filter(ono=ono).first()
        status = validated_data.get('status')

        item_nos = []
        items_to_process = validated_data.get('items', [])
        items = []
        all_items = OrderProduct.objects.filter(ono=ono).values_list('no', flat=True)

        for item in items_to_process:
            order_item_code = item.get('order_item_code')
            order_item_parts = order_item_code.split('-')
            item_no = int(order_item_parts[-1])
            item_nos.append(item_no)
            order_product = OrderProduct.objects.filter(ono=ono, no=item_no).first()
            if order_product:

                # Update the status of the order product
                order_product.claim_status = status
                order_product.status = status
                order_product.save()

                items.append({
                    'order_item_code': order_item_code,
                    'quantity': order_product.buy_ea,
                })

                # exchange_variant_code = item.get('exchange_variant_code')
                # if exchange_variant_code:
                #     new_product_no = self.get_variant_code(exchange_variant_code)
                #     if new_product_no:
                #         OrderProduct.objects.create(
                #             ono=ono,
                #             pno=new_product_no,
                #             qty=item['quantity'],
                #             prd_type=1,
                #             stat=1,
                #             ostat=0,
                #             status='PAY_WAITING',
                #             pay_status='PAY_WAITING',
                #             dlv_status='STANDBY'
                            
                #             
                #         )

        # Check if all items are being processed
        all_items_processed = set(item_nos) == set(all_items)

        if status == 'RETURN_REQUEST' and all_items_processed:
            # Update order status to 'EXCHANGE_REQUEST'
            original_order_status = order.status
            order.status = 'RETURN_REQUEST'
            order.save()
            OrderStatLog.objects.create(
                ono=ono,
                status=order.status,
                ori_status=original_order_status,
                member_id=order.member_id,
                member_no=order.member_no if order.member_no is not None else 0,
                admin_id='api',
                admin_no=1,
                reg_date=int(time.time()),  # Use current timestamp
                system='N', 
                content='Order status update',
                pno=None,
                payment_no=None,
            )
        # elif self.validated_data['claim_status'] == 'EXCHANGE_DONE':
        #     if all_items_processed:  # Check if all items are being processed
        #         # Update order status to 'EXCHANGE_DONE'
        #         original_order_status = order.status
        #         order.status = 'EXCHANGE_DONE'
        #         order.save()
        #         OrderStatLog.objects.create(
        #             ono=ono,
        #             status=order.status,
        #             ori_status=original_order_status,
        #             member_id=order.member_id,
        #             member_no=order.member_no if order.member_no is not None else 0,
        #             admin_id='api',
        #             admin_no=1,
        #             reg_date=int(time.time()),  # Use current timestamp
        #             system='N', 
        #             content='Order status update',
        #             pno=None,
        #             payment_no=None,
        #         )
                
        #         pno2 = '@' + '@'.join(map(str, item_nos)) + '@'
        #         OrderPayment.objects.create(
        #             ono=ono,
        #             pno='@@',
        #             pno2=pno2,
        #             pay_type=2,  # need to check (currntly, it's 무통장입금 )
        #             amount=0,  # Or other appropriate value
        #             dlv_prc=0,  # Or other appropriate value
        #             add_dlv_prc=0,
        #             ex_dlv_type=1,
        #             ex_dlv_prc=0,
        #             emoney_prc=0,
        #             milage_prc=0,
        #             repay_emoney=0,
        #             repay_milage=0,
        #             reason='Exchange Completed',
        #             comment='Exchange Completed',
        #             cpn_no=0,
        #             reg_date=int(time.time()),
        #             confirm_date=int(time.time()),
        #             bank='',
        #             bank_name='',
        #             bank_account='',
        #             type=1,
        #             stat=2
        #         )

        return {
            "shop_no": 1,
            "order_id": ono,
            "status": 'excepted',  # Assuming only status excepted can process
            "claim_code": f"C{ono}",  # Assuming claim code format for exchange
            "pickup_completed": "F",
            "items": items,
        }


class OrderReturnUpdateItemSerializer(BaseSerializer):
    order_item_code = serializers.CharField()
    quantity = serializers.IntegerField(required=False, allow_null=True)


class OrderReturnUpdateSerializer(BaseSerializer):
    order_id = serializers.CharField(help_text="Order number")
    claim_code = serializers.CharField(help_text="Return claim code")
    status = serializers.CharField(help_text="Return status")
    pickup_completed = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    carrier_id = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    return_invoice_no = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    return_shipping_company_name = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    return_invoice_success = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    return_invoice_fail_reason = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    recover_inventory = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    # exchanged_after_collected = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    items = serializers.ListField(child=OrderReturnUpdateItemSerializer())
    request_pickup = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    pickup = serializers.JSONField(required=False, allow_null=True)
    undone = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    add_memo_too = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    undone_reason_type = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    undone_reason = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    expose_order_detail = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    exposed_undone_reason = serializers.CharField(required=False, allow_blank=True, allow_null=True)

    @staticmethod
    def validate_status(status):
        if status == 'processing':
            return 'RETURN_COLLECTING'
        elif status == 'returned':
            return 'RETURN_DONE'
        else:
            raise serializers.ValidationError(
                "[Status] must enter 'processing' or 'returned' to request withdrawal. (parameter.status)")

    def validate(self, data):
        order_id = data.get('order_id')
        claim_code = data.get('claim_code')

        order = Order.objects.filter(ono=order_id).first()
        if not order:
            raise serializers.ValidationError(
                {"order_id": f"[order_id] {order_id} is not found. (parameter.order_id)"})
        
        # Validate claim_code format
        if not claim_code.startswith(f"C{order_id}"):
            raise serializers.ValidationError(
                {"claim_code": f"[claim_code] {claim_code} is invalid format. (parameter.claim_code)"})

        if 'items' not in data or not data['items']:
            raise serializers.ValidationError({"items": "[Items] must be a list of items. (parameter.items)"})

        for item in data.get('items', []):
            order_item_code = item.get('order_item_code')
            try:
                order_item_parts = order_item_code.split('-')
                if len(order_item_parts) < 2:
                    raise serializers.ValidationError(
                        {"items": f"[Order_item_code] {order_item_code} is invalid format. (parameter.items)"})

                item_order_id = '-'.join(order_item_parts[:-1])
                item_no = order_item_parts[-1]
                if item_order_id != order_id:
                    raise serializers.ValidationError(
                        {"items": f"[Order_item_code] {order_item_code} does not belong to the order {order_id}. "
                                  f"(parameter.items)"})

                order_product = OrderProduct.objects.filter(ono=order_id, no=item_no).first()
                if not order_product:
                    raise serializers.ValidationError(
                        {"items": f"[Order_item_code] {order_item_code} is not found. (parameter.items)"})
            except (IndexError, ValueError):
                raise serializers.ValidationError(
                    {"items": f"[Order_item_code] {order_item_code} is invalid format. (parameter.items)"})

        undone = data.get('undone')
        if undone and undone != 'T':
            raise serializers.ValidationError(
                {"undone": "[Undone] must enter 'T' to request withdrawal. (parameter.undone)"})

        self.order = order
            
        return data

    def create(self, validated_data):
        order_id = validated_data.get('order_id')
        claim_code = validated_data.get('claim_code')
        order = Order.objects.filter(ono=order_id).first()
        items = validated_data.get('items', [])
        status = validated_data.get('status')

        order_items = []
        item_nos = []
        for item in items:
            order_item_code = item.get('order_item_code')
            order_item_parts = order_item_code.split('-')
            item_no = int(order_item_parts[-1])
            item_nos.append(item_no)

            order_product = OrderProduct.objects.filter(ono=order_id, no=item_no).first()
            if order_product:
                order_product.claim_status = status
                order_product.status = status
                order_product.save()

                # Add memo to the Product model if 'add_memo_too' is 'T'
                if validated_data.get('add_memo_too') == 'T':
                    order = Order.objects.filter(ono=order_product.ono).first()
                    if order:
                        order.mng_memo = (order.mng_memo or '') + '\n반품 완료(API)'
                        order.save()

                order_items.append({
                    'order_item_code': order_item_code
                })
        # Check if all items are being processed
        all_items = OrderProduct.objects.filter(ono=order_id).values_list('no', flat=True)
        all_items_processed_or_returned = set(item_nos) == set(all_items)
        if all_items_processed_or_returned:
            original_order_status = order.status
            order.status = status
            order.save()
            OrderStatLog.objects.create(
                ono=order_id,
                status=order.status,
                ori_status=original_order_status,
                member_id=order.member_id,
                member_no=order.member_no if order.member_no is not None else 0,
                admin_id='api',
                admin_no=1,
                reg_date=int(time.time()),  
                system='N', 
                content='Order status update',
                pno=None,
                payment_no=None,
            )

        return {
            "shop_no": 1,
            "order_id": order_id,
            "claim_code": claim_code,
            # assuming that only processing and returned status can be processed
            "status": 'processing' if status == 'RETURN_COLLECTING' else 'returned',
            # "pickup_completed": None, 
            "carrier_id": self.order.dlv_no,
            "return_invoice_no": None,
            "return_shipping_company_name": None,
            "items": order_items,
            "recover_inventory": "T",
            "request_pickup": "T",
            "pickup": {
                "name": self.order.addressee_name,
                "phone": self.order.addressee_phone,
                "cellphone": self.order.addressee_cell,
                "zipcode": self.order.addressee_zip,
                "address1": self.order.addressee_addr1,
                "address2": self.order.addressee_addr2,
            },
            "return_invoice_success": None,
            "return_invoice_fail_reason": None,
            "undone": validated_data.get('undone', None),
            "add_memo_too": validated_data.get('add_memo_too', None),
            "undone_reason_type": None,
            "undone_reason": None,
            "expose_order_detail": None,
            "exposed_undone_reason": None,
        }


class BulkOrderReturnUpdateSerializer(BaseSerializer):
    shop_no = serializers.IntegerField()
    requests = serializers.ListField(child=OrderReturnUpdateSerializer())


class BulkOrderReturnSerializer(BaseSerializer):
    shop_no = serializers.IntegerField()
    requests = serializers.ListField(child=OrderReturnSerializer())


class OrderReturnRequestSerializer(BaseSerializer):
    order_id = serializers.CharField(help_text="Order number")
    items = serializers.ListField(child=OrderReturnUpdateItemSerializer())
    request_pickup = CustomBooleanField(inpfname='request_pickup', help_text="Request pickup")
    pickup = serializers.JSONField(required=False, allow_null=True)
    tracking_no = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    shipping_company_name = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    reason_type = serializers.CharField(help_text="type of reason")
    reason = serializers.CharField(
        required=False, allow_blank=True, max_length=2000, help_text="Reason",
        error_messages={
            'max_length': 'Reason must be less than 2000 characters. (parameter.reason)'
        })
    refund_bank_name = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    refund_bank_code = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    refund_bank_account_no = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    refund_bank_account_holder = serializers.CharField(required=False, allow_blank=True, allow_null=True)

    @staticmethod
    def validate_reason_type(reason_type):
        if reason_type not in ['A', 'E', 'K', 'J', 'I']:
            raise serializers.ValidationError(
                f"[reason_type] {reason_type} is invalid. Must be one of ['A', 'E', 'K', 'J', 'I']. "
                f"(parameter.reason_type)")

        return reason_type

    def validate(self, data):
        order_id = data.get('order_id')
        order = Order.objects.filter(ono=order_id).first()
        if not order:
            raise serializers.ValidationError({"order_id": f"[order_id] {order_id} is not found. (parameter.order_id)"})

        if 'items' not in data or not data['items']:
            data['items'] = []
            order_products = OrderProduct.objects.filter(ono=order_id)
            for order_product in order_products:
                # if order_product.dlv_status not in ['PLACE', 'STANDBY']:
                #     raise raise_custom_error({"error": {"code": 422, "message": f"Order item {order_product.no}
                #     cannot be exchanged."}}, 422)
                data['items'].append({
                    'order_item_code': f"{order_id}-{order_product.no}",
                    'quantity': order_product.buy_ea
                })
        else:
            for item in data.get('items', []):
                order_item_code = item['order_item_code']
                try:
                    order_item_parts = order_item_code.split('-')
                    if len(order_item_parts) < 2:
                        raise serializers.ValidationError(
                            {"items": f"[Order_item_code] {order_item_code} is invalid format. (parameter.items)"})

                    item_order_id = '-'.join(order_item_parts[:-1])
                    item_no = order_item_parts[-1]
                    if item_order_id != order_id:
                        raise serializers.ValidationError(
                            {"items": f"[Order_item_code] {order_item_code} does not belong to the order {order_id}. "
                                      f"(parameter.items)"})

                    order_product = OrderProduct.objects.filter(ono=order_id, no=item_no).first()
                    if not order_product:
                        raise serializers.ValidationError(
                            {"items": f"[Order_item_code {order_item_code} is not found. (parameter.items)"})

                    if order_product.claim_status == 'RETURN_REQUEST':
                        raise serializers.ValidationError(
                            {"items": f"[Order_item_code] {order_item_code} already in stage return request. "
                                      f"(parameter.items)"})

                    if order_product.status == 'RETURN_DONE':
                        raise serializers.ValidationError(
                            {"items": f"[Order_item_code] {order_item_code} already return done. "
                                      f"(parameter.items)"})

                    if item['quantity'] != order_product.buy_ea:
                        raise serializers.ValidationError(
                            {"items": f"Requested quantity for {order_item_code} is not matched with the purchased "
                                      f"quantity. (parameter.items)"})
                except (IndexError, ValueError):
                    raise serializers.ValidationError(
                        {"items": f"[Order_item_code] {order_item_code} is invalid format. (parameter.items)"})
        return data

    def create(self, validated_data):
        ono = validated_data.get('order_id')
        order = Order.objects.filter(ono=ono).first()

        item_nos = []
        # total_amount = 0
        all_items = OrderProduct.objects.filter(ono=ono).values_list('no', flat=True)
        items_to_process = validated_data.get('items', [])
        pickup_data = validated_data.get('pickup', None)
        tracking_no = validated_data.get('tracking_no', None)

        if not items_to_process:
            items_to_process = [{'order_item_code': f"{ono}-{item_no}"} for item_no in all_items]

        items = []
        for item in items_to_process:
            order_item_code = item['order_item_code']
            order_item_parts = order_item_code.split('-')
            item_no = int(order_item_parts[-1])
            item_nos.append(item_no)
            order_product = OrderProduct.objects.filter(ono=ono, no=item_no).first()
            if order_product:
                # Update the status of the order product
                order_product.claim_status = 'RETURN_REQUEST'
                order_product.status = 'RETURN_REQUEST'
                if tracking_no:
                    order_product.dlv_code = tracking_no
                if pickup_data:
                    order_product.r_name = pickup_data.get('name')
                    order_product.r_phone = pickup_data.get('phone')
                    order_product.r_cell = pickup_data.get('cellphone')
                    order_product.r_zip = pickup_data.get('zipcode')
                    order_product.r_addr1 = pickup_data.get('address1')
                    order_product.r_addr2 = pickup_data.get('address2')
                order_product.save()

                items.append({
                    'order_item_code': order_item_code,
                    'quantity': order_product.buy_ea
                })

        original_order_status = order.status

        all_items_canceled = set(item_nos) == set(all_items)
        if all_items_canceled:
            order.status = 'RETURN_REQUEST'
            order.save()
            OrderStatLog.objects.create(
                ono=ono,
                status=order.status,
                ori_status=original_order_status,
                member_id=order.member_id,
                member_no=order.member_no if order.member_no is not None else 0,
                admin_id='api',
                admin_no=1,
                reg_date=int(time.time()),  # Use current timestamp
                system='N',
                content='Order status update',
                pno=None,
                payment_no=None,
            )

        return {
            "shop_no": 1,
            "order_id": ono,
            "items": items
        }


class BulkOrderReturnRequestSerializer(BaseSerializer):
    shop_no = serializers.IntegerField()
    requests = serializers.ListField(child=OrderReturnRequestSerializer())


class OrderReturnReversalSerializer(BaseSerializer):
    order_id = serializers.CharField(required=False)
    order_item_code = serializers.ListField(
        child=serializers.CharField()
    )
    undone = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    reason_type = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    reason = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    display_reject_reason = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    reject_reason = serializers.CharField(required=False, allow_blank=True, allow_null=True)

    def validate(self, data):
        order_id = self.context['order_id']

        order = Order.objects.filter(ono=order_id).first()
        if not order:
            raise NotFound({"error": {"code": 404, "message": f"[order_id] {order_id} is not found."}})
        
        for order_item_code in data['order_item_code']:
            order_item_parts = order_item_code.split('-')
            if len(order_item_parts) < 2:
                raise raise_custom_error({"error": {"code": 422, "message": f"Invalid order item code format: {order_item_code}"}}, 422)

            item_order_id = '-'.join(order_item_parts[:-1])
            item_no = order_item_parts[-1]
            if item_order_id != order_id:
                raise NotFound({"error": {"code": 404, "message": f"Order item {order_item_code} does not belong to the order {order_id}."}})

            order_product = OrderProduct.objects.filter(ono=order_id, no=item_no).first()
            if not order_product:
                raise NotFound({"error": {"code": 404, "message": f"Order item {order_item_code} not found."}})

            if order_product.status != 'RETURN_REQUEST':
                raise raise_custom_error({"error": {"code": 422, "message": f"Order item {order_product.no} cannot be reversed. Only items with status 'RETURN_REQUEST' can be reversed."}}, 422)

            if data['undone'] and data['undone'] != 'T':
                raise raise_custom_error({"error": {"code": 422, "message": "You must enter 'T' to request withdrawal"}}, 422)

        return data

    def save(self):
        order_id = self.context['order_id']
        order = Order.objects.filter(ono=order_id).first()
        order_item_codes = self.validated_data.get('order_item_code', [])

        order_items = []
        item_nos = []
        for order_item_code in order_item_codes:
            order_item_parts = order_item_code.split('-')
            item_no = int(order_item_parts[-1])
            item_nos.append(item_no)

            order_product = OrderProduct.objects.filter(ono=order_id, no=item_no).first()
            if order_product:

                # Update the status of the order product
                order_product.claim_status = 'RETURN_REJECT'
                order_product.status = 'RETURN_REJECT'
                order_product.save()

                order_items.append(order_item_code)

        # Check if all items are being processed
        all_items = OrderProduct.objects.filter(ono=order_id).values_list('no', flat=True)
        all_items_processed = set(item_nos) == set(all_items)

        if all_items_processed:
            original_order_status = order.status
            order.status = 'RETURN_REJECT'
            order.save()
            OrderStatLog.objects.create(
                ono=order_id,
                status=order.status,
                ori_status=original_order_status,
                member_id=order.member_id,
                member_no=order.member_no if order.member_no is not None else 0,
                admin_id='api',
                admin_no=1,
                reg_date=int(time.time()),  
                system='N', 
                content='Order status update',
                pno=None,
                payment_no=None,
            )

        self._saved_data = {
            "shop_no": 1,
            "order_id": order_id,
            "order_item_code": order_items,
            "undone": self.validated_data['undone'],
            "additional_payment_gateway_cancel": {
                "success": None,
                "fail": None 
            }
        }

        return self._saved_data

    def to_representation(self, instance):
        return self._saved_data


class NewOrderReturnReversalSerializer(BaseSerializer):
    # order_item_code = serializers.ListField(child=serializers.CharField(), required=True)
    # claim_code = None
    order_id = serializers.CharField(help_text="Order number")
    order_item_code = serializers.ListField(
        child=serializers.CharField()
    )
    undone = serializers.CharField(help_text="Whether undone or not")
    reason_type = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    reason = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    display_reject_reason = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    reject_reason = serializers.CharField(required=False, allow_blank=True, allow_null=True)

    def validate(self, data):
        order_id = data.get('order_id')
        undone = data.get('undone')
        order_item_code = data.get('order_item_code', [])

        order = Order.objects.filter(ono=order_id).first()
        if not order:
            raise serializers.ValidationError({"order_id": f"[order_id] {order_id} is not found. (parameter.order_id)"})

        if not isinstance(order_item_code, list) or not order_item_code:
            raise serializers.ValidationError(
                {"order_item_code": "Order item codes cannot be empty. (parameter.order_item_code)"})

        if undone != 'T':
            raise serializers.ValidationError(
                {"undone": "[Undone] must enter 'T' to request withdrawal. (parameter.undone)"})
        
        for order_item in order_item_code:
            order_item_parts = order_item.split('-')
            try:
                if len(order_item_parts) < 2:
                    raise serializers.ValidationError(
                        {"order_item_code": f"Order item {order_item} is invalid format. "
                                            f"(parameter.order_item_code)"})

                item_order_id = '-'.join(order_item_parts[:-1])
                item_no = order_item_parts[-1]
                if item_order_id != order_id:
                    raise serializers.ValidationError(
                        {"order_item_code": f"Order item {order_item} does not belong to the order {order_id}. "
                                            f"(parameter.order_item_code"})

                order_product = OrderProduct.objects.filter(ono=order_id, no=item_no).first()
                if not order_product:
                    raise serializers.ValidationError(
                        {"order_item_code": f"Order item {order_item} is not found. (parameter.order_item_code)"})

                if order_product.status != 'RETURN_REQUEST':
                    raise serializers.ValidationError(
                        {"order_item_code": f"Order item {order_item} is not in return request state to reject "
                                            f"return. (parameter.order_item_code)"})
            except (IndexError, ValueError):
                raise serializers.ValidationError(
                    {"order_item_code": f"Order item {order_item} is invalid format. (parameter.order_item_code)"})
        
        return data

    def create(self, validated_data):
        order_id = validated_data.get('order_id')
        order = Order.objects.filter(ono=order_id).first()

        # Log the original order status before updating
        original_order_status = order.status
        recent_log = OrderStatLog.objects.filter(ono=order_id).order_by('-reg_date').first()
        if recent_log:
            # Log the status update for the order
            OrderStatLog.objects.create(
                ono=order_id,
                status=order.status,
                ori_status=original_order_status,
                member_id=order.member_id,
                member_no=order.member_no if order.member_no is not None else 0,
                admin_id='api',
                admin_no=1,
                reg_date=int(time.time()),  
                system='N', 
                content='Order status update',
                pno=None,
                payment_no=None,
            )
            order.status = recent_log.ori_status
            order.save()

        # Update the status of the specified order items
        items_to_update = validated_data.get('order_item_code', [])
        items = []
        for order_item_code in items_to_update:
            order_item_parts = order_item_code.split('-')
            item_no = int(order_item_parts[-1])

            order_product = OrderProduct.objects.filter(ono=order_id, no=item_no).first()
            if order_product:
                recent_log = OrderProductLog.objects.filter(
                    ono=order_id, opno=order_product.no).order_by('-reg_date').first()
                if recent_log:
                    order_product.status = recent_log.pay_status  
                order_product.claim_status = "RETURN_REJECT"
                order_product.status = "RETURN_REJECT"
                order_product.save()
                items.append({
                    'order_item_code': f"{order_id}-{order_product.no}"
                })
        return {
            "shop_no": 1,
            "order_id": order_id,
            "undone": validated_data.get('undone', 'T'),
            "order_item_code": items,
            "additional_payment_gateway_cancel": {
                "success": [
                    None
                ],
                "fail": None
                }
            }


class NewBulkOrderReturnRequestSerializer(serializers.Serializer):
    shop_no = serializers.IntegerField()
    requests = serializers.ListField(child=NewOrderReturnReversalSerializer())
