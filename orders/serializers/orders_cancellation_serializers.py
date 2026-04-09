from orders.serializers.cancellation_serializers import OrderCancellationReversalSerializer
import time
from rest_framework import serializers
from orders.models.orders_models import OrderProduct, Order, OrderStatLog, OrderProductLog


class NewOrderCancellationReversalSerializer(OrderCancellationReversalSerializer):
    order_item_code = serializers.ListField(child=serializers.CharField(), required=True)
    claim_code = None

    def validate(self, data):
        order_id = data.get('order_id')
        order_item_code = data.get('order_item_code')

        if not isinstance(order_item_code, list) or not order_item_code:
            raise serializers.ValidationError(
                {'order_item_code': 'Order item code must be a list of item_code. (parameter.order_item_code)'})

        for item_code in order_item_code:
            try:
                parts = item_code.split('-')
                order_id_from_item_code = '-'.join(parts[:-1])
                order_item = parts[-1]

                if order_id != order_id_from_item_code:
                    raise serializers.ValidationError({
                        'order_item_code': f'Order item code {item_code} does not belong to order {order_id}. '
                                           f'(parameter.order_item_code)'
                    })
                try:
                    item = OrderProduct.objects.only('status').get(ono=order_id, no=order_item)
                    if item.status == 'CANCEL_REJECT':
                        raise serializers.ValidationError({
                            'order_item_code': f'Order item code {item_code} is already cancel rejected. '
                                               f'(parameter.order_item_code)'
                        })
                    elif item.status != 'CANCEL_REQUEST':
                        raise serializers.ValidationError({
                            'order_item_code': f'Order item code {item_code} is not in a cancel request state. '
                                               f'(parameter.order_item_code)'
                        })
                except OrderProduct.DoesNotExist:
                    raise serializers.ValidationError({
                        'order_item_code': f'Order item code {item_code} is not found. (parameter.order_item_code)'
                    })

            except ValueError:
                raise serializers.ValidationError(
                    {'order_item_code': f'Order item code {item_code} is invalid. (parameter.order_item_code)'})

        # commented, check order product first
        # if all order product is in cancel request state => order status also update to cancel request
        # order = Order.objects.filter(ono=order_id).first()
        # if not order:
        #     raise serializers.ValidationError(
        #         {"order_id": f"[order_id] {order_id} is not found. (parameter.order_id"})
        #
        # if not order.status == 'CANCEL_REQUEST':
        #     # or order.stat == 12 or order.stat2 == 12):
        #     raise serializers.ValidationError(
        #         {"order_id": f"Order {order_id} is not in a cancel request state. (parameter.status"})

        return data

    def save(self):
        order_id = self.validated_data.get('order_id')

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
        order_products = OrderProduct.objects.filter(ono=order_id)
        items = []
        for order_product in order_products:
            recent_log = OrderProductLog.objects.filter(ono=order_id, opno=order_product.no).order_by \
                ('-reg_date').first()
            if recent_log:
                order_product.status = recent_log.pay_status
            order_product.claim_status = "CANCEL_REJECT"
            order_product.status = 'CANCEL_REJECT'
            order_product.save()
            items.append({
                'order_item_code': f"{order_id}-{order_product.no}"
            })

        self._saved_data = {
            "shop_no": 1,
            "order_id": order_id,
            "undone": self.validated_data.get('undone', 'T'),
            "items": items,
        }


class NewBulkOrderCancellationRequestSerializer(serializers.Serializer):
    shop_no = serializers.IntegerField()
    requests = serializers.ListField(child=NewOrderCancellationReversalSerializer())
