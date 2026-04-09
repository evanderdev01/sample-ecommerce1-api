from django.utils import timezone
from rest_framework import serializers
from orders.models.orders_models import OrderProduct, Order
from orders.utils.constant import CONST_ORDER_SHIPMENT_REVERSE_STATUS, CONST_ORDER_SHIPMENT_STATUS
from shipping.models import DeliveryUrl
from utils.base_serializer import BaseModelSerializer
import time


class ShipmentCreateSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(default=1, read_only=True, help_text='Shop number')
    tracking_no = serializers.CharField(source='dlv_code', required=True, help_text='Tracking number')
    shipping_company_code = serializers.CharField(source='dlv_no', help_text='Shipping company code')
    status = serializers.CharField(help_text='Shipping status')
    order_id = serializers.CharField(source='ono', required=True, help_text='Order ID')
    shipping_code = serializers.CharField(required=False, allow_null=True, help_text='Shipping code')
    order_item_code = serializers.ListField(
        child=serializers.CharField(), required=True, allow_null=False, allow_empty=False,
        help_text="Order item code")
    carrier_id = serializers.IntegerField(required=False, help_text='Order ID')

    @staticmethod
    def validate_shipping_company_code(shipping_company_code):
        try:
            if len(shipping_company_code) != 4:
                raise serializers.ValidationError(
                    f"[shipping_company_code] {shipping_company_code} is invalid (expected 4-digit number string). "
                    f"(parameter.shipping_company_code)")
            if not DeliveryUrl.objects.filter(no=shipping_company_code).exists():
                raise serializers.ValidationError(
                    f"[shipping_company_code] {shipping_company_code} is not found. (parameter.shipping_company_code)")
        except ValueError:
            raise serializers.ValidationError(
                f"[shipping_company_code] {shipping_company_code} is invalid. (parameter.shipping_company_code)")

        return shipping_company_code

    @staticmethod
    def validate_status(status):
        # Check if status is valid
        if status not in ['standby', 'shipping', 'shipped']:
            raise serializers.ValidationError(
                {"status": "Status is invalid (must be 'standby', 'shipping' or 'shipped'). (parameter.status)"})

        return CONST_ORDER_SHIPMENT_REVERSE_STATUS.get(status)

    def validate(self, data):
        order_id = data.get('ono')
        status = data.get('status')
        shipping_code = data.get('shipping_code')
        dlv_no = int(data.get('dlv_no'))
        carrier_id = data.get('carrier_id')

        if dlv_no and carrier_id and dlv_no != carrier_id:
            raise serializers.ValidationError(
                {"tracking_no": "[carrier_id] does not match [shipping_company_code]. "
                                "(parameter.company_shipping_code, parameter.carrier_id)"})

        if dlv_no:
            data['dlv_no'] = "{:04d}".format(dlv_no)

        # Check if the order exists
        order = Order.objects.filter(ono=order_id).exists()
        if not order:
            raise serializers.ValidationError({'order_id': f"[order_id] {order_id} is not found. (parameter.order_id)"})

        # Validate shipping_code
        if shipping_code:
            if not shipping_code.startswith('D-'):
                raise serializers.ValidationError(
                    {'shipping_code': f"[Shipping code] {shipping_code} is invalid format (must start with 'D-'). "
                                      f"(parameter.shipping_code)"})
            parts = shipping_code.split('-')
            expected_order_id = '-'.join(parts[1:3])
            if expected_order_id != order_id:
                raise serializers.ValidationError(
                    {"shipping_code": f"[Shipping code] {shipping_code} does not match order ID. "
                                      f"(parameter.shipping_code)"})

        # Validate order_item_code
        order_item_codes = data.get('order_item_code')
        item_codes = []
        for item_code in order_item_codes:
            try:
                order_item_parts = item_code.split('-')
                if len(order_item_parts) < 2:
                    raise serializers.ValidationError(
                        {"order_item_code": f"[order_item_code] {item_code} is invalid format. "
                                            f"(parameter.order_item_code)"})
            except ValueError:
                raise serializers.ValidationError(
                    {"order_item_code": f"[order_item_code] {item_code} is invalid format. "
                                        f"(parameter.order_item_code)"})

            item_order_id = '-'.join(order_item_parts[:-1])
            item_no = order_item_parts[-1]
            if item_order_id != order_id:
                raise serializers.ValidationError(
                    {"order_item_code": f"[order_item_code] {item_code} does not belong to the order {order_id}."
                                        f" (parameter.order_item_code)"})
            try:
                if not OrderProduct.objects.filter(ono=order_id, no=item_no).exists():
                    raise serializers.ValidationError(
                        {"order_item_code": f"[order_item_code] {item_code} is not found. (parameter.order_item_code)"})
            except ValueError:
                raise serializers.ValidationError(
                    {"order_item_code": f"[order_item_code] {item_code} is invalid. (parameter.order_item_code)"})

            if item_no in item_codes:
                raise serializers.ValidationError(
                    {"order_item_code": f"[order_item_code] must be unique in the request. "
                                        f"(parameter.order_item_code)"})
            item_codes.append(item_no)

        data['order_item_code'] = item_codes
        return data

    def create(self, validated_data):
        print("Validated data before create:", validated_data)
        order_item_codes = validated_data.get('order_item_code')
        shipping_status = validated_data.get('status')
        order_id = validated_data.get('ono')

        # Order update
        order_instance = Order.objects.filter(ono=order_id)
        current_time = timezone.now()
        current_timestamp = int(time.mktime(current_time.timetuple()))
        update_fields = {
            "status": shipping_status,
            "dlv_code": validated_data.get('dlv_code'),
            "dlv_no": validated_data.get('dlv_no'),
        }
        if shipping_status == 'PLACE':
            update_fields["date3"] = current_timestamp
        elif shipping_status == 'DELIVERING':
            update_fields["date4"] = current_timestamp
        elif shipping_status == 'DELIVERED':
            update_fields["date5"] = current_timestamp

        order_instance.update(**update_fields)

        # Order Product update
        order_items = OrderProduct.objects.filter(ono=order_id, no__in=order_item_codes)

        update_data = {
            "status": shipping_status,
            "dlv_status": shipping_status,
            "dlv_code": validated_data.get('dlv_code'),
            "dlv_no": validated_data.get('dlv_no'),
        }
        if shipping_status == 'PLACE':
            update_data.update({"date3": current_time})
        elif shipping_status == 'DELIVERING':
            update_data.update({"date4": current_time})
        elif shipping_status == 'DELIVERED':
            update_data.update({"date5": current_time})

        order_items.update(**update_data)

        validated_data['status'] = CONST_ORDER_SHIPMENT_STATUS.get(validated_data['status'])
        validated_data['order_item_code'] = [f"{order_id}-{item}" for item in order_item_codes]
        dlv_code_group = OrderProduct.objects.filter(ono=order_id).values_list('dlv_code', flat=True).distinct()
        dlv_code_index = list(dlv_code_group).index(order_items[0].dlv_code)
        validated_data['shipping_code'] = f"D-{order_id}-{dlv_code_index:02d}"
        return validated_data

    class Meta:
        model = OrderProduct
        fields = ["shop_no", "tracking_no", "shipping_company_code", "status", "order_id", "shipping_code",
                  "order_item_code", "carrier_id"]


class BulkShipmentCreateSerializer(serializers.Serializer):
    shop_no = serializers.IntegerField()
    requests = serializers.ListField(child=serializers.DictField())


class ShipmentUpdateSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(default=1, read_only=True, help_text='Shop number')
    order_id = serializers.CharField(source='ono', required=True, help_text='Order ID')
    shipping_code = serializers.CharField(required=True, allow_null=True, help_text='Shipping code')
    status = serializers.CharField(required=False, help_text='Shipping status')
    status_additional_info = serializers.CharField(required=False, allow_null=True,
                                                   help_text='Status additional information')
    tracking_no = serializers.CharField(source='dlv_code', required=False, allow_null=True,
                                        help_text='Shipping tracking number')
    shipping_company_code = serializers.CharField(source='dlv_no', required=False, allow_null=True,
                                                  help_text='Shipping company code')

    @staticmethod
    def validate_shipping_company_code(shipping_company_code):
        if shipping_company_code is None:
            return shipping_company_code
        try:
            if len(shipping_company_code) != 4:
                raise serializers.ValidationError(
                    f"[shipping_company_code] {shipping_company_code} is invalid (expected 4-digit number string). "
                    f"(parameter.shipping_company_code)")
            if not DeliveryUrl.objects.filter(no=shipping_company_code).exists():
                raise serializers.ValidationError(
                    f"[shipping_company_code] {shipping_company_code} is not found. (parameter.shipping_company_code)")
        except ValueError:
            raise serializers.ValidationError(
                f"[shipping_company_code] {shipping_company_code} is invalid. (parameter.shipping_company_code)")

        return shipping_company_code

    @staticmethod
    def validate_status(status):
        # Check if status is valid
        if status not in CONST_ORDER_SHIPMENT_REVERSE_STATUS.keys():
            raise serializers.ValidationError(
                "Status is invalid (must be 'standby' or 'shipping' or 'shipped). (parameter.status)")

        return CONST_ORDER_SHIPMENT_REVERSE_STATUS.get(status)

    def validate(self, data):
        order_id = data.get('ono')
        tracking_no = data.get('dlv_code')
        shipping_company_code = data.get('dlv_no')
        status = data.get('status')
        shipping_code = data.get('shipping_code')

        if tracking_no and not shipping_company_code:
            raise serializers.ValidationError(
                {"shipping_company_code": "Shipping company code is required when tracking number is provided. "
                                          "(parameter.shipping_company_code)"})
        if tracking_no and status:
            raise serializers.ValidationError(
                {"status": "Status cannot be used when tracking number is provided. (parameter.status)"})
        if status and (tracking_no or shipping_company_code):
            raise serializers.ValidationError(
                {"tracking_number": "Tracking number and shipping company code cannot be used when status is provided. "
                                    "(parameter.tracking_number, parameter.shipping_company_code)"})

        # Check if the order exists
        if not Order.objects.filter(ono=order_id).exists():
            raise serializers.ValidationError({'order_id': f"[order_id] {order_id} is not found. (parameter.order_id)"})

        try:
            if not shipping_code.startswith('D-'):
                raise serializers.ValidationError(
                    {"shipping_code": "[Shipping code] is invalid (must start with 'D-'). "
                                      "(parameter.shipping_code)"})
            parts = shipping_code[2:].split('-')
            expected_order_id = '-'.join(parts[:-1])
            dlv_code_idx = int(parts[-1])
            if expected_order_id != order_id:
                raise serializers.ValidationError(
                    {'shipping_code': f"[Shipping code] {shipping_code} does not match order ID. "
                                      f"(parameter.shipping_code)"})

        except ValueError:
            raise serializers.ValidationError(
                {"shipping_code": f"[Shipping code] {shipping_code} is invalid format. (parameter.shipping_code)"})

        try:
            dlv_code_group = OrderProduct.objects.filter(ono=order_id).values_list('dlv_code', flat=True).distinct()
            dlv_code = dlv_code_group[dlv_code_idx]
            # order_item_codes = OrderProduct.objects.filter(
            #     ono=order_id, dlv_code=dlv_code).values_list('no', flat=True)
            order_items = OrderProduct.objects.filter(ono=order_id, dlv_code=dlv_code)
        except (ValueError, IndexError):
            raise serializers.ValidationError(
                {"shipping_code": f"[Shipping code] {shipping_code} is not found. (parameter.shipping_code)"})

        # data['order_item_codes'] = order_item_codes
        data['order_items'] = order_items

        data.pop('status_additional_info', None)
        data.pop('shipping_code', None)
        data['original_dlv_code'] = dlv_code
        data['original_dlv_no'] = OrderProduct.objects.filter(
            ono=order_id, dlv_code=dlv_code).values_list('dlv_no', flat=True)[0]

        return data

    def update(self, instance, validated_data):
        order_id = validated_data.get('ono')
        shipping_status = validated_data.get('status')
        dlv_code = validated_data.get('dlv_code')
        dlv_no = validated_data.get('dlv_no')

        # Order update
        order_instance = Order.objects.filter(ono=order_id)
        current_time = timezone.now()
        current_timestamp = int(time.mktime(current_time.timetuple()))
        update_fields = {}
        update_data = {}

        if dlv_code is not None:
            update_fields["dlv_code"] = dlv_code
            update_data["dlv_code"] = dlv_code
        else:
            dlv_code = validated_data.get('original_dlv_code')

        if dlv_no is not None:
            update_fields["dlv_no"] = dlv_no
            update_data["dlv_no"] = dlv_no
        else:
            dlv_no = validated_data.get('original_dlv_no')

        if shipping_status:
            if shipping_status == 'PLACE':
                update_fields["status"] = shipping_status
                update_fields["date3"] = current_timestamp
            elif shipping_status == 'DELIVERING':
                update_fields["status"] = shipping_status
                update_fields["date4"] = current_timestamp
            elif shipping_status == 'DELIVERED':
                update_fields["status"] = shipping_status
                update_fields["date5"] = current_timestamp

        order_instance.update(**update_fields)

        if shipping_status:
            if shipping_status == 'PLACE':
                update_data.update({
                    "status": 'PLACE',
                    "dlv_status": shipping_status,
                    "date3": current_time
                })
            elif shipping_status == 'DELIVERING':
                update_data.update({
                    "status": "DELIVERING",
                    "dlv_status": shipping_status,
                    "date4": current_time
                })
            elif shipping_status == 'DELIVERED':
                update_data.update({
                    "status": "DELIVERED",
                    "dlv_status": shipping_status,
                    "date5": current_time
                })

        # OrderProduct.objects.filter(ono=order_id).update(**update_data)
        validated_data['order_items'].update(**update_data)
        validated_data['order_item_codes'] = OrderProduct.objects.filter(
                ono=order_id, dlv_code=dlv_code).values_list('no', flat=True)

        status = CONST_ORDER_SHIPMENT_STATUS.get(shipping_status, None)
        # if not status:
        #     status = OrderProduct.objects.filter(
        #         ono=order_id, dlv_code=validated_data.get('dlv_code')).values_list('status', flat=True)
        #     status = CONST_ORDER_SHIPMENT_STATUS.get(status[0])

        self._saved_data = {
            'shop_no': 1,
            'order_id': validated_data['ono'],
            'order_item_codes': [f"{validated_data['ono']}-{item_no}"
                                 for item_no in validated_data['order_item_codes']],
            "tracking_no": dlv_code,
            "shipping_company_code": "{:04d}".format(int(dlv_no)),
            'status_additional_info': None,
        }

        if status is not None:
            self._saved_data['status'] = status

        return instance

    def to_representation(self, instance):
        return self._saved_data
        # representation = super().to_representation(instance)
        #
        # return representation

    class Meta:
        model = OrderProduct
        fields = ["shop_no", "order_id", "status", "status_additional_info", "shipping_code", "tracking_no",
                  "shipping_company_code"]


class BulkShipmentUpdateSerializer(serializers.Serializer):
    shop_no = serializers.IntegerField()
    requests = serializers.ListField(child=serializers.DictField())