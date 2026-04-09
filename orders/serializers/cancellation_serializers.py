import time
from django.db.models import Subquery, OuterRef, IntegerField
from django.db.models.functions import Cast
from drf_spectacular.utils import extend_schema_field
from rest_framework.exceptions import NotFound
from rest_framework import serializers
from customers.models import CustomerConsultation
from orders.models.orders_models import OrderPayment, OrderProduct, Order, OrderStatLog, OrderProductLog
from orders.serializers.orders_items_serializers import OrderItemSerializer
from orders.utils.constant import (
    CONST_MAPPING_CLAIM_REASON_TYPE, CONST_BASE_PAYMENT_METHOD_REVERSE, CONST_MAPPING_ORDER_CANCEL_REFUND_METHOD_CODE,
    CONST_MAPPING_CLAIM_REASON_TYPE_REVERSE, CONST_MAPPING_CANCEL_ORDER_STATUS
)
from utils.base_serializer import (
    BaseModelSerializer, CustomFloatField, CustomInvertFloatField, CustomListSerializer,
    CustomCharField, BaseSerializer
)
from products.models.products_filed_models import ProductFiled
from products.models.products_models import Product, ProductGift
from shipping.models import DeliveryUrl, ProductDeliverySet


class OrderItemCancellationSerializer(serializers.Serializer):
    order_item_code = serializers.CharField()
    quantity = serializers.IntegerField()


class OrderCancellationSerializer(BaseSerializer):
    order_id = serializers.CharField(required=True, help_text="Order number")
    status = serializers.CharField(help_text="Order status")
    reason = serializers.CharField(
        required=False, allow_blank=True, max_length=2000,
        error_messages={
            'max_length': 'Reason must be less than 2000 characters. (parameter.reason)'
        })
    claim_reason_type = serializers.CharField(required=False, allow_blank=True)
    add_memo_too = serializers.CharField(required=False, allow_blank=True)
    recover_coupon = serializers.CharField(required=False, allow_blank=True)
    recover_coupon_no = serializers.ListField(
        child=serializers.IntegerField(), required=False
    )
    recover_inventory = serializers.CharField(required=False, allow_blank=True)
    refund_method_code = serializers.CharField(required=False)
    refund_bank_code = serializers.CharField(required=False, allow_blank=True)
    refund_bank_account_no = serializers.CharField(required=False, allow_blank=True)
    refund_bank_account_holder = serializers.CharField(required=False, allow_blank=True)
    payment_gateway_cancel = serializers.CharField(required=False, allow_blank=True)
    items = OrderItemCancellationSerializer(many=True, required=True)

    @staticmethod
    def validate_status(status):
        if status == 'canceled':
            return 'CANCEL_DONE'
        elif status == 'canceling':
            return 'CANCEL_REQUEST'
        else:
            raise serializers.ValidationError(
                "status is invalid (should be canceled or canceling). (parameter.status)")

    @staticmethod
    def validate_claim_reason_type(claim_reason_type):
        if claim_reason_type not in ('A', 'B', 'F', 'K', 'I'):
            raise serializers.ValidationError(
                "claim_reason_type is invalid, should be in ('A', 'B', 'F', 'K', 'I'). (parameter.claim_reason_type)")

        return claim_reason_type

    @staticmethod
    def validate_refund_method_code(refund_method_code):
        if refund_method_code not in ('T', 'F', 'M', 'G', 'C', 'D', 'Z', 'O', 'I'):
            raise serializers.ValidationError(
                "[refund_method_code] is invalid, should be in ('T', 'F', 'M', 'G', 'C', 'D', 'Z', 'O', 'I'). "
                "(parameter.refund_method_code)")

        return refund_method_code

    def validate(self, data):
        order_id = data.get('order_id')
        status = data.get('status')
        refund_method_code = data.get('refund_method_code', "")
        if refund_method_code == "T":
            if not data.get('refund_bank_code'):
                raise serializers.ValidationError({
                    "refund_bank_code": "[refund_bank_code] is required when [refund_method_code] is set as [T]. "
                                        "(parameter.refund_bank_code)"})
            if not data.get('refund_bank_account_no'):
                raise serializers.ValidationError({
                    "refund_bank_code": "[refund_bank_account_no] is required when [refund_method_code] is set as [T]. "
                                        "(parameter.refund_bank_account_no)"})
            if not data.get('refund_bank_account_holder'):
                raise serializers.ValidationError({
                    "refund_bank_code": "[refund_bank_account_holder] is required when [refund_method_code] is set "
                                        "as [T]. (parameter.refund_bank_account_holder)"})

        try:
            if not Order.objects.filter(ono=order_id).exists():
                raise serializers.ValidationError(
                    {"order_id": f"[order_id] {order_id} is not found. (parameter.order_id)"})
        except ValueError:
            raise serializers.ValidationError(
                {"order_id": f"[order_id] {order_id} is invalid. (parameter.order_id)"})

        items = data.get('items', [])

        if not (isinstance(items, list)) or not items:
            raise serializers.ValidationError({"items": "Items should be a list of items. (parameter.items)"})

        for item in items:
            order_item_code = item['order_item_code']
            try:
                order_item_parts = order_item_code.split('-')
                if len(order_item_parts) < 2:
                    raise serializers.ValidationError(
                        {"items": f"Order item code {order_item_code} is invalid format. (parameter.items)"})

                item_order_id = '-'.join(order_item_parts[:-1])
                item_no = order_item_parts[-1]
            except (ValueError, IndexError):
                raise serializers.ValidationError(
                    {"items": f"Order item code {order_item_code} is invalid. (parameter.items)"})

            if item_order_id != order_id:
                raise serializers.ValidationError(
                    {"items": f"Order item code {order_item_code} does not belong to the order {order_id}. "
                              f"(parameter.items)"})

            order_product = OrderProduct.objects.only(
                'buy_ea', 'status', 'dlv_status').filter(ono=order_id, no=item_no).first()
            if not order_product:
                raise serializers.ValidationError(
                    {"items": f"Order item {order_item_code} is not found. (parameter.items)"})

            if item['quantity'] != order_product.buy_ea:
                raise serializers.ValidationError(
                    {"items": f"Requested quantity for {order_item_code} does not matched with purchased quantity. "
                              f"(parameter.items)"})

            # Check status
            if order_product.status == data['status']:
                raise serializers.ValidationError(
                    {"items": f"Order item {order_item_code} already updated to "
                              f"{CONST_MAPPING_CANCEL_ORDER_STATUS.get(status)}. (parameter.items)"})

            if order_product.status == "CANCEL_DONE" and status == "canceling":
                raise serializers.ValidationError(
                    {"items": f"Order item {order_item_code} already canceled. (parameter.items)"})

            # Check dlv_status
            if order_product.dlv_status not in ['PLACE', 'STANDBY']:
                raise serializers.ValidationError(
                    {"items": f"Order item {order_item_code} cannot be canceled. (Only items with dlv_status PLACE "
                              f"or STANDBY can be canceled. (parameter.items)"})

        return data

    def create(self, validated_data):
        ono = validated_data.get('order_id')
        order = Order.objects.filter(ono=ono).first()

        item_nos = []
        total_amount = 0
        all_items = OrderProduct.objects.filter(ono=ono).values_list('no', flat=True)
        items_to_process = validated_data.get('items', [])
        # if not items_to_process:
        #     items_to_process = [{'order_item_code': f"{ono}-{item_no}"} for item_no in all_items]

        items = []
        for item in items_to_process:
            order_item_code = item['order_item_code']
            order_item_parts = order_item_code.split('-')
            item_no = int(order_item_parts[-1])
            item_nos.append(item_no)
            order_product = OrderProduct.objects.filter(ono=ono, no=item_no).first()
            if order_product:
                # Update the status of the order product
                order_product.claim_status = validated_data['status']
                order_product.status = validated_data['status']
                order_product.save()

                # Calculate the actual paid amount for the item
                item_amount = order_product.total_prc - (
                    order_product.sale0 + order_product.sale1 + order_product.sale2 +
                    order_product.sale3 + order_product.sale4 + order_product.sale5 +
                    order_product.sale6 + order_product.sale7 + order_product.sale8 +
                    order_product.sale9
                )

                # Update repay_prc and repay_date
                order_product.repay_prc = item_amount
                order_product.repay_date = int(time.time())
                order_product.save()

                total_amount += item_amount
                items.append({
                    'order_item_code': order_item_code,
                    'quantity': order_product.buy_ea
                })
        # Check if all items are being processed
        exclude_item_process = OrderProduct.objects.filter(
            ono=ono, status=validated_data['status']).exclude(no__in=item_nos).values_list('no', flat=True)
        item_nos = set(item_nos) | set(exclude_item_process)
        all_items_canceled = set(item_nos) == set(all_items)
        claim_code_suffix = ''

        original_order_status = order.status
        if validated_data['status'] == 'CANCEL_REQUEST' and all_items_canceled:
            # Update order status to 'CANCEL_REQUEST'
            original_order_status = order.status

            order.status = 'CANCEL_REQUEST'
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

        elif validated_data['status'] == 'CANCEL_DONE':
            time_now = int(time.time())
            pno2 = '@' + '@'.join(map(str, item_nos)) + '@'

            refund_method_code = validated_data.get('refund_method_code', "")
            reason_type = validated_data.get('claim_reason_type', "")
            reason = CONST_MAPPING_CLAIM_REASON_TYPE_REVERSE.get(reason_type, "")
            comment = validated_data.get('reason', "")

            pay_type = CONST_MAPPING_ORDER_CANCEL_REFUND_METHOD_CODE.get(refund_method_code, "0")
            if all_items_canceled:  # Check if all items are being canceled
                total_amount += order.dlv_prc
                # Update order status to 'CANCEL_DONE'
                original_order_status = order.status
                order.status = 'CANCEL_DONE'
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
            claim_code_suffix = OrderPayment.objects.create(
                ono=ono,
                pno='@@',
                pno2=pno2,
                pay_type=pay_type,
                amount=-total_amount,
                dlv_prc=-order.dlv_prc if all_items_canceled else 0,
                add_dlv_prc=0,
                ex_dlv_type=1,
                ex_dlv_prc=0,
                emoney_prc=0,
                milage_prc=0,
                repay_emoney=0,
                repay_milage=0,
                reason=reason,
                comment=comment,
                cpn_no=0,
                reg_date=time_now,
                confirm_date=time_now,
                bank=validated_data.get('refund_bank_code', ""),
                bank_name=validated_data.get('refund_bank_account_holder', ""),
                bank_account=validated_data.get('refund_bank_account_no', ""),
                type=1,
                stat=2
            ).no

        claim_code = f"C{ono}-{claim_code_suffix}" if claim_code_suffix else f"C{ono}"

        return {
            "shop_no": 1,
            "order_id": ono,
            "status": CONST_MAPPING_CANCEL_ORDER_STATUS.get(validated_data['status']),
            "claim_code": claim_code,
            "items": items
        }


class BulkOrderCancellationSerializer(serializers.Serializer):
    shop_no = serializers.IntegerField()
    requests = serializers.ListField(child=OrderCancellationSerializer())


class OrderCancellationReversalSerializer(BaseSerializer):
    order_id = serializers.CharField(required=True, help_text="Order number")
    claim_code = serializers.CharField(required=True, help_text="Claim code")
    recover_inventory = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    undone = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    add_memo_too = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    undone_reason_type = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    undone_reason = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    expose_order_detail = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    exposed_undone_reason = serializers.CharField(required=False, allow_blank=True, allow_null=True)

    def validate(self, data):
        order_id = data['order_id']
        claim_code = data['claim_code']

        if not Order.objects.filter(ono=order_id).exists():
            raise serializers.ValidationError({'order_id': f"[order_id] {order_id} is not found. (parameter.order_id)"})

        # if not order.status == 'CANCEL_REQUEST':
        #         # or order.stat == 12 or order.stat2 == 12):
        #     raise serializers.ValidationError(
        #         {"order_id": f"Order {order_id} is not in a cancel request state."})

        if claim_code == f"C{order_id}":
            if not OrderProduct.objects.filter(ono=order_id, status='CANCEL_REQUEST').exists():
                raise serializers.ValidationError(
                    {"claim_code": f"Order {order_id} does not have any items in cancel request state. "
                                   f"(parameter.claim_code)"})
        else:
            if not claim_code.startswith(f"C{order_id}"):
                raise serializers.ValidationError(
                    {"claim_code": f"[claim_code] {claim_code} is invalid format. (parameter.claim_code)"})

            parts = claim_code[1:].split('-')
            order_id_from_claim_code = '-'.join(parts[:-1])
            order_cancel_id = parts[-1]

            if order_id_from_claim_code != order_id:
                raise serializers.ValidationError(
                    {"claim_code": f"Claim code {claim_code} does not match with order_id {order_id}. "
                                   f"(parameter.claim_code)"})

            if not OrderPayment.objects.filter(ono=order_id, no=order_cancel_id).exists():
                raise NotFound({"error": {"code": 404, "message": f"Claim code is not found. (parameter.claim_code)"}})

            raise serializers.ValidationError(
                {"claim_code": f"Cancellation request {claim_code} has already been processed and cannot be updated. "
                               f"(parameter.claim_code)"}
            )

        return data

    def create(self, validated_data):
        order_id = validated_data['order_id']
        claim_code = validated_data['claim_code']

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

        # Update the status of the order items
        order_products = OrderProduct.objects.filter(ono=order_id, status='CANCEL_REQUEST')
        items = []
        for order_product in order_products:
            recent_log = OrderProductLog.objects.filter(ono=order_id, opno=order_product.no).order_by('-reg_date').first()
            if recent_log:
                order_product.status = recent_log.pay_status
            order_product.claim_status = "CANCEL_REJECT"
            order_product.status = "CANCEL_REJECT"
            order_product.save()
            items.append({
                'order_item_code': f"{order_id}-{order_product.no}"
            })

        return {
            "shop_no": 1,
            "order_id": order_id,
            "claim_code": claim_code,
            "recover_inventory": validated_data.get('recover_inventory', None),
            "items": items,
            "undone": validated_data.get('undone', 'T'),
            # "add_memo_too": self.validated_data.get('add_memo_too', None),
            # "undone_reason_type": self.validated_data.get('undone_reason_type', None),
            # "undone_reason": self.validated_data.get('undone_reason', None),
            # "expose_order_detail": self.validated_data.get('expose_order_detail', None),
            # "exposed_undone_reason": self.validated_data.get('exposed_undone_reason', None),
            "add_memo_too": None,
            "undone_reason_type": None,
            "undone_reason": None,
            "expose_order_detail": None,
            "exposed_undone_reason": None,
        }

# class BulkOrderCancellationReversalSerializer(serializers.Serializer):
#     shop_no = serializers.IntegerField()
#     requests = serializers.ListField(child=OrderCancellationReversalSerializer())


class CancellationSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(read_only=True, default=1, help_text="Shop number")
    order_id = serializers.SerializerMethodField(help_text="Order number")
    claim_code = serializers.CharField(help_text="Claim code")
    claim_reason_type = serializers.SerializerMethodField(help_text="Reason for cancellation")
    claim_reason = serializers.SerializerMethodField(help_text="Reason for cancellation")
    refund_methods = serializers.SerializerMethodField(help_text="Refund methods")
    refund_reason = serializers.CharField(  # Not implemented
        read_only=True, default="", help_text="Reason for refund")
    # order_price_amount = CustomInvertFloatField(inp_field='order_price_amount', source='amount', help_text="Amount")
    order_price_amount = serializers.SerializerMethodField(help_text="Order price amount")

    refund_amounts = serializers.SerializerMethodField(help_text="Refund amounts")

    shipping_fee = CustomInvertFloatField(inp_field='shipping_fee', source='dlv_prc', required=False, help_text="Shipping fee")
    return_ship_type = serializers.SerializerMethodField(help_text="Return shipping type")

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
    point_used = CustomFloatField(inp_field='point_used', source='milage_prc', required=False, help_text="Point used")
    credit_used = CustomFloatField(inp_field='credit_used', source='emoney_prc', required=False, help_text="Credit used")
    undone = serializers.SerializerMethodField(help_text="""Undo 
                                               T: Yes, F: No""")
    undone_reason_type = serializers.CharField(  # not implemented
        read_only=True, default=None, help_text="Reason for undoing")
    undone_reason = serializers.CharField(  # not implemented
        read_only=True, default=None, help_text="Reason for undoing (Details)")
    expose_order_detail = serializers.CharField(  # not implemented
        read_only=True, default=None, help_text="display reason in order details")
    exposed_undone_reason = serializers.CharField(  # not implemented
        read_only=True, default=None, help_text="Reason for undoing (Storefront)")
    items = serializers.SerializerMethodField(help_text="Cancellation items")
    include_tax = serializers.SerializerMethodField(help_text="Include tax")
    tax = serializers.SerializerMethodField(help_text="Tax")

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
    
    @extend_schema_field({'type': 'string'})
    def get_claim_reason(self, obj):
        # cancel_done_items = self.context['related_cancel_items'].filter(status='CANCEL_DONE')
        # cancel_done_item_nos = [str(item.no) for item in cancel_done_items]
        # most_recent_date = None
        # comment = None
        #
        # for payment in self.context['order_payments']:
        #     # Parse pno2 field to get item numbers
        #     payment_item_nos = payment.pno2.strip('@').split('@')
        #
        #     # Check if any of the cancel_done_item_nos are in payment_item_nos
        #     if any(item_no in payment_item_nos for item_no in cancel_done_item_nos):
        #         if most_recent_date is None or payment.reg_date > most_recent_date:
        #             comment = payment.comment
        #
        # # Use the most recent reason to get the claim reason type

        return self.context['order_payments'].comment if self.context['order_payments'] else None

    @extend_schema_field({'type': 'string'})
    def get_claim_reason_type(self, obj):
        # cancel_done_items = self.context['related_cancel_items'].filter(status='CANCEL_DONE')
        # cancel_done_item_nos = [str(item.no) for item in cancel_done_items]
        # most_recent_reason = None
        # most_recent_date = None
        #
        # for payment in self.context['order_payments']:
        #     # Parse pno2 field to get item numbers
        #     payment_item_nos = payment.pno2.strip('@').split('@')
        #
        #     # Check if any of the cancel_done_item_nos are in payment_item_nos
        #     if any(item_no in payment_item_nos for item_no in cancel_done_item_nos):
        #         if most_recent_date is None or payment.reg_date > most_recent_date:
        #             most_recent_reason = payment.reason
        #             most_recent_date = payment.reg_date
        #
        # # Use the most recent reason to get the claim reason type
        # if most_recent_reason:
        #     return CONST_MAPPING_CLAIM_REASON_TYPE.get(most_recent_reason, 'I')

        claim_reason_type = CONST_MAPPING_CLAIM_REASON_TYPE.get(
             self.context['order_payments'].reason, 'I') if self.context['order_payments'] else 'I'

        return claim_reason_type

    @extend_schema_field({'type': 'string'})
    def get_refund_methods(self, obj):
        refund_methods = []
        related_cancel_item_nos = [str(item.no) for item in self.context['related_cancel_items']]

        # for payment in self.context['order_payments']:
        #     # Parse pno2 field to get item numbers
        #     payment_item_nos = payment.pno2.strip('@').split('@')
        #
        #     # Check if any of the related_cancel_item_nos are in payment_item_nos
        #     if any(f'@{item_no}@' in payment.pno2 for item_no in related_cancel_item_nos):
        #         # Map pay_type to a string using CONST_BASE_PAYMENT_METHOD_REVERSE
        #         pay_type_str = CONST_BASE_PAYMENT_METHOD_REVERSE.get(payment.pay_type, 'etc')
        #         refund_methods.append(pay_type_str)

        payment_method = self.context['order_payments'].pay_type if self.context['order_payments'] else None
        payment_method = CONST_BASE_PAYMENT_METHOD_REVERSE.get(payment_method, 'etc')
        refund_methods.append(payment_method)

        return list(set(refund_methods))
    
    @extend_schema_field({'type': 'string', 'example': '0.00'})
    def get_order_price_amount(self, obj):
        return "{:.2f}".format(self.context['order'].pay_prc)

    @extend_schema_field({'type': 'string', 'example': '0.00'})
    def get_refund_amounts(self, obj):
        refund_amounts = {}
        related_cancel_item_nos = [str(item.no) for item in self.context['related_cancel_items']]

        payment = self.context['order_payments']

        if not payment:
            return None

        # Parse pno2 field to get item numbers
        payment_item_nos = payment.pno2.strip('@').split('@')

        # Check if any of the related_cancel_item_nos are in payment_item_nos
        if any(item_no in payment_item_nos for item_no in related_cancel_item_nos):
            if payment.type == "1" and payment.stat == "2":
                # Map pay_type to a string using CONST_BASE_PAYMENT_METHOD_REVERSE
                pay_type_str = CONST_BASE_PAYMENT_METHOD_REVERSE.get(payment.pay_type, 'etc')
                if pay_type_str not in refund_amounts:
                    refund_amounts[pay_type_str] = 0.0
                refund_amounts[pay_type_str] += payment.amount
        # Include repay_milage if it's not 0.0
        if self.context['order'].repay_milage != 0.0:
            if 'points' not in refund_amounts:
                refund_amounts['points'] = 0.0
            refund_amounts['points'] += self.context['order'].repay_milage

        refund_amounts_list = [
            {'payment_method': method, 'amount': f"{abs(amount):.2f}"}
            for method, amount in refund_amounts.items()
        ]
        return refund_amounts_list

    @extend_schema_field({'type': 'string'})
    def get_return_ship_type(self, obj):
        return_ship_type = self.context['order_payments'].ex_dlv_type if self.context['order_payments'] else None
        return 'Not charge' if return_ship_type == "1" else 'Charge'

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_undone(self, obj):
        try:
            recent_payment = OrderPayment.objects.filter(ono=self.context['order'].ono).order_by('-no').first()
            if recent_payment.stat == 2 and recent_payment.type == 4:
                return 'T'
            return 'F'
        except:
            return 'F'

    @extend_schema_field({'type': 'string', 'example': None})
    def get_items(self, obj):
        # Use self.related_cancel_items to get the items
        order_items_queryset = self.context['related_cancel_items']
        order_items = order_items_queryset.values('no', 'pno', 'complex_no', 'dlv_no')

        products = [item['pno'] for item in order_items]
        order_products_no = [item['no'] for item in order_items]
        erp_complex = [item['complex_no'] for item in order_items]
        dlv_nos = [item['dlv_no'] for item in order_items]

        products_mapping = Product.objects.filter(no__in=products).values()
        delivery_set_nos = [item['delivery_set'] for item in products_mapping]

        products_mapping = {product['no']: product for product in products_mapping}
        order_payment_mapping = OrderPayment.objects.filter(
            ono=self.context['order'].ono, stat__in=[1, 2], type=1).values(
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

        customer_consultation_mapping = CustomerConsultation.objects.filter(
            ono=self.context['order'].ono).values('ono', 'content').first()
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
                "amount": self.context['order'].tax
            }
        ]

    class Meta:
        model = OrderProduct
        fields = ["shop_no", "order_id", "claim_code", "claim_reason_type", "claim_reason", "refund_methods",
                  "refund_reason", "order_price_amount", "refund_amounts", "shipping_fee", "return_ship_type",
                  "defer_commission", "partner_discount_amount", "add_discount_amount", "member_grade_discount_amount",
                  "shipping_discount_amount", "coupon_discount_amount", "point_used", "credit_used",
                  "undone", "undone_reason_type", "undone_reason", "expose_order_detail", "exposed_undone_reason",
                  "items", "include_tax", "tax"]
