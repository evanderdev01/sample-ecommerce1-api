import time
from rest_framework import serializers
from orders.models.orders_models import OrderProduct, Order, OrderStatLog
from orders.serializers.cancellation_serializers import OrderItemCancellationSerializer
from utils.base_serializer import BaseSerializer


class OrderCancellationRequestSerializer(BaseSerializer):
    order_id = serializers.CharField(required=True, help_text="Order number")
    reason = serializers.CharField(
        required=False, allow_blank=True, max_length=2000,
        error_messages={
            'max_length': 'Reason must be less than 2000 characters. (parameter.reason)'
        })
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

    def validate(self, data):
        order_id = data.get('order_id')
        try:
            if not Order.objects.filter(ono=order_id).exists():
                raise serializers.ValidationError(
                    {"order_id": f"[order_id] {order_id} is not found. (parameter.order_id)"})
        except ValueError:
            raise serializers.ValidationError(
                {"order_id": f"[order_id] {order_id} is not valid. (parameter.order_id)"})

        if 'items' not in data or not data['items']:
            data['items'] = []
            order_products = OrderProduct.objects.filter(ono=order_id)
            for order_product in order_products:
                if order_product.dlv_status not in ['PLACE', 'STANDBY']:
                    raise serializers.ValidationError(
                        {"items": f"Order item {order_id}-{order_product.no} cannot be canceled (Only items with "
                                  f"dlv_status PLACE or STANDBY can be canceled.) (parameter.items)"})

                if order_product.claim_status == 'CANCEL_DONE':
                    raise serializers.ValidationError(
                        {"items": f"Order item {order_id}-{order_product.no} already canceled. "
                                  f"(parameter.items)"})

                if order_product.claim_status == 'CANCEL_REQUEST':
                    raise serializers.ValidationError(
                        {"items": f"Order item {order_id}-{order_product.no} is already requested to be canceled. "
                                  f"(parameter.items)"})

                data['items'].append({
                    'order_item_code': f"{order_id}-{order_product.no}",
                    'quantity': order_product.buy_ea
                })
        else:
            for item in data.get('items', []):
                order_item_code = item['order_item_code']
                order_item_parts = order_item_code.split('-')
                if len(order_item_parts) < 2:
                    raise serializers.ValidationError(
                        {"items": f"Invalid order item code format: {order_item_code}. (parameter.items)"})

                item_order_id = '-'.join(order_item_parts[:-1])
                item_no = order_item_parts[-1]
                if item_order_id != order_id:
                    raise serializers.ValidationError(
                        {"items": f"Order item {order_item_code} does not belong to the order {order_id}. "
                                  f"(parameter.items"})
                try:
                    order_product = OrderProduct.objects.filter(ono=order_id, no=item_no).first()
                    if not order_product:
                        raise serializers.ValidationError({
                            "items": f"Order item {order_item_code} not found. (parameter.items"})
                except ValueError:
                    raise serializers.ValidationError(
                        {"items": f"Order item {order_item_code} not is invalid. (parameter.items)"})

                if item['quantity'] != order_product.buy_ea:
                    raise serializers.ValidationError(
                        {"items": f"Requested quantity for {order_item_code} is not matched with the purchased "
                                  f"quantity. (parameter.items)"})

                # Check dlv_status
                if order_product.dlv_status not in ['PLACE', 'STANDBY']:
                    raise serializers.ValidationError(
                        {"items": f"Order item {order_item_code} cannot be canceled. Only items with dlv_status "
                                  f"PLACE or STANDBY can be canceled. (parameter.items)"})

                if order_product.claim_status == 'CANCEL_DONE':
                    raise serializers.ValidationError(
                        {"items": f"Order item {order_id}-{order_product.no} already canceled. "
                                  f"(parameter.items)"})

                if order_product.claim_status == 'CANCEL_REQUEST':
                    raise serializers.ValidationError(
                        {"items": f"Order item {order_item_code} is already requested to be canceled. "
                                  f"(parameter.items)"})

        return data

    def create(self, validated_data):
        ono = validated_data.get('order_id')
        items_to_process = validated_data.get('items', [])
        order = Order.objects.filter(ono=ono).first()

        item_nos = []
        total_amount = 0
        all_items = OrderProduct.objects.filter(ono=ono).values_list('no', flat=True)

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
                order_product.claim_status = 'CANCEL_REQUEST'
                order_product.status = 'CANCEL_REQUEST'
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

        original_order_status = order.status

        all_items_canceled = set(item_nos) == set(all_items)
        if all_items_canceled:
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

        return {
            "shop_no": 1,
            "order_id": ono,
            "items": items
        }


class BulkOrderCancellationRequestSerializer(serializers.Serializer):
    shop_no = serializers.IntegerField()
    requests = serializers.ListField(child=OrderCancellationRequestSerializer())

