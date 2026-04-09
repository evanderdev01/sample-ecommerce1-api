from django.utils import timezone
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from orders.models.orders_models import OrderProduct, Order
from orders.utils.constant import CONST_ORDER_SHIPMENT_STATUS, CONST_ORDER_SHIPMENT_REVERSE_STATUS
from shipping.models import DeliveryUrl
from utils.base_serializer import BaseModelSerializer, CustomListSerializer, CustomCharField
from utils.custom_vaildation_error import raise_custom_error
import time
from rest_framework.exceptions import NotFound


class OrderShipmentSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(default=1, read_only=True, help_text='Shop number')
    shipping_code = serializers.SerializerMethodField(help_text='Shipping code')
    order_id = serializers.CharField(source='ono', help_text='Order ID')
    tracking_no = serializers.CharField(source='dlv_code', read_only=True, default=None, help_text='Tracking number')
    tracking_no_updated_date = serializers.CharField(
        read_only=True, default=None, help_text='Tracking number updated date')
    shipping_company_code = serializers.CharField(source='dlv_no', help_text='Shipping company code')
    items = serializers.SerializerMethodField(default=None, help_text='Items')


    def validate(self, data):
        order_id = self.context.get('order_id') or data.get('order_id')
        if not order_id:
            raise raise_custom_error({"error": {"code": 422, "message": "Order ID is required."}}, 422)
        
        order = Order.objects.filter(ono=order_id).first()
        if not order:
            raise NotFound({"error": {"code": 404, "message": f"[order_id] {order_id} is not found."}})
        
        
        
        return data
    

    @extend_schema_field({'type': 'array', 'items': {'type': 'object', 'properties': {
        'order_item_code': {'type': 'string'},
        'status': {'type': 'string'}
    }}})
    def get_items(self, obj):
        order_items = OrderProduct.objects.filter(ono=obj.ono, dlv_code=obj.dlv_code).order_by('no')
        items_list = []

        for item in order_items:
            items_list.append({
                "order_item_code": f"{item.ono}-{item.no}",
                "status": CONST_ORDER_SHIPMENT_STATUS.get(item.status, 'standby'),
            })
        
        return items_list
    
    def get_shipping_code(self, obj):
        order_items = OrderProduct.objects.filter(ono=obj.ono).order_by('no')
        dlv_code_group = OrderProduct.objects.filter(ono=obj.ono).values_list('dlv_code', flat=True).distinct()
        dlv_code_index = list(dlv_code_group).index(obj.dlv_code)
        return f"D-{obj.ono}-{dlv_code_index:02d}"

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if data['shipping_company_code'] is not None:
            data['shipping_company_code'] = "{:04d}".format(int(data['shipping_company_code']))
        return data

    def __init__(self, *args, **kwargs):
        fields = kwargs.pop("fields", None)

        if fields:
            for item in dict(self.fields):
                if item not in fields:
                    self.fields.pop(item)

        super().__init__(*args, **kwargs)

    class Meta:
        model = OrderProduct
        fields = ["shop_no", "shipping_code", "order_id", "tracking_no", "tracking_no_updated_date",
                  "shipping_company_code", "items",
                  ]


class OrderShipmentCreateSerializer(BaseModelSerializer):
    tracking_no = serializers.CharField(source='dlv_code', help_text='Tracking number')
    shipping_code = serializers.CharField(required=False, allow_null=True, help_text='Shipping code')
    shipping_company_code = serializers.CharField(source='dlv_no', help_text='Shipping company code')
    status = serializers.CharField(help_text='Shipping status')
    order_item_code = CustomListSerializer(
        inp_field='order_item_code', child=CustomCharField(inp_field='order_item_code'), required=True,
        allow_null=False, allow_empty=False,
        help_text="Order item code")

    def validate(self, data):
        order_id = self.context.get('order_id') or data.get('order_id')
        if not order_id:
            raise raise_custom_error({"error": {"code": 422, "message": "Order ID is required."}}, 422)
        
        order = Order.objects.filter(ono=order_id).first()
        if not order:
            raise NotFound({"error": {"code": 404, "message": f"[order_id] {order_id} is not found."}})
        
        return data

    def validate_order_item_code(self, order_item_code):
        if not order_item_code:
            raise serializers.ValidationError('[order_item_code] is required. (parameter.order_item_code)')
        
        item_codes = []
        count_order = self.context.get('count_order', 0)
        order_id = self.context.get('order_id', None)
        order_items = self.context.get('order_items', None)

        if not order_items:
            raise serializers.ValidationError('[order_items] context is missing.')

        for idx, item_code in enumerate(order_item_code):
            try:
                order_id_item, serial = self.manipulate_input_order_code(item_code)
                item_codes.append(serial)
                if order_id_item != order_id:
                    raise serializers.ValidationError(
                        f'[order_item_code[{idx}]] does not match order_id. (parameter.order_item_code[{idx}])')
                if not any(item.no == serial for item in order_items):
                    raise serializers.ValidationError(
                        f'[order_item_code[{idx}]] is not found in order items. (parameter.order_item_code[{idx}])')

            except Exception as e:
                raise serializers.ValidationError(
                    f'[order_item_code[{idx}]] is invalid. (parameter.order_item_code[{idx}])')
        
        return item_codes
    
    def manipulate_input_order_code(self, order_item_code):
        if not isinstance(order_item_code, str):
            order_item_code = str(order_item_code)

        parts = order_item_code.split('-')
        if len(parts) != 3:
            raise ValueError(f'Invalid order item code format. Expected three parts separated by hyphens, got {len(parts)} parts. Received: {order_item_code}')

        order_id_item = f"{parts[0]}-{parts[1]}"
        try:
            serial = int(parts[2])
        except ValueError:
            raise ValueError('Invalid order item code format. Expected the last part to be an integer.')

        return order_id_item, serial
    
    @staticmethod
    def validate_status(status):
        if status not in CONST_ORDER_SHIPMENT_REVERSE_STATUS.keys():
            raise serializers.ValidationError('[status] is invalid. (parameter.process_status)')

        return CONST_ORDER_SHIPMENT_REVERSE_STATUS.get(status, '')

    
    @staticmethod
    def validate_shipping_company_code(shipping_company_code):
        try:
            if len(shipping_company_code) != 4:
                raise serializers.ValidationError(
                    f"[shipping_company_code] {shipping_company_code} is invalid (expected 4-digit number string). "
                    f"(parameter.shipping_company_code)")
            delivery_url = DeliveryUrl.objects.get(no=shipping_company_code)
            # Format the shipping company code as a 4-digit string
            return "{:04d}".format(int(delivery_url.no))
        except DeliveryUrl.DoesNotExist:
            raise serializers.ValidationError(f'[shipping_company_code] {shipping_company_code} is not found. '
                                              f'(parameter.shipping_company_code)')
        except ValueError:
            raise serializers.ValidationError(f'[shipping_company_code] {shipping_company_code} is invalid. '
                                              f'(parameter.shipping_company_code)')

    def create(self, validated_data):
        order_item_codes = validated_data.pop('order_item_code')
        shipping_status = validated_data.pop('status')
        order_id = self.context.get('order_id')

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
        order_items = self.context.get('order_items')
        update_data = []
        for code in order_item_codes:
            item_no = int(str(code).split('-')[-1])
            try:
                order_item = order_items.get(no=item_no)
                update_data.append(order_item)
            except OrderProduct.DoesNotExist:
                raise serializers.ValidationError(f"Order item with code {code} not found.")

        for data in update_data:
            data.status = shipping_status
            data.dlv_status = shipping_status
            data.dlv_code = validated_data.get('dlv_code')
            data.dlv_no = validated_data.get('dlv_no')
            if shipping_status == 'PLACE':
                data.date3 = current_time
            elif shipping_status == 'DELIVERING':
                data.date4 = current_time
            elif shipping_status == 'DELIVERED':
                data.date5 = timezone.now()
            data.save()

        return validated_data

    class Meta:
        model = OrderProduct
        fields = ["tracking_no", "shipping_code", "shipping_company_code", "status", "order_item_code"]



class BulkOrderShipmentSerializer(serializers.Serializer):
    shop_no = serializers.IntegerField()
    requests = serializers.ListField(child=OrderShipmentSerializer())


class OrderShipmentUpdateSerializer(serializers.ModelSerializer):
    status = serializers.CharField(help_text='Shipping status')
    status_additional_info = serializers.CharField(required=False, allow_null=True, help_text='Status additional information')
    tracking_no = serializers.CharField(source='dlv_code', required=False, allow_null=True, help_text='Shipping tracking number')
    shipping_company_code = serializers.CharField(source='dlv_no', required=False, allow_null=True, help_text='Shipping company code')

    def update(self, instance, validated_data):
        shipping_status = validated_data.get('status')
        shipping_update = {}

        if shipping_status == 'PLACE':
            shipping_update.update({'date3': timezone.now()})
        elif shipping_status == 'DELIVERING':
            shipping_update.update({'date4': timezone.now()})
        elif shipping_status == 'DELIVERED':
            shipping_update.update({'date5': timezone.now()})
        
        shipping_update.update({
            "status": shipping_status,
            "dlv_status": shipping_status,
            "dlv_no": validated_data.get('dlv_no', instance.dlv_no),
            "dlv_code": validated_data.get('dlv_code', instance.dlv_code)
        })
        instance.status = shipping_status
        instance.dlv_status = shipping_status
        instance.dlv_no = validated_data.get('dlv_no', instance.dlv_no)
        instance.dlv_code = validated_data.get('dlv_code', instance.dlv_code)

        instance.save()

        return instance

    @staticmethod
    def validate_status(status):
        if status not in CONST_ORDER_SHIPMENT_REVERSE_STATUS.keys():
            raise serializers.ValidationError('[status] is invalid. (parameter.process_status)')
        return CONST_ORDER_SHIPMENT_REVERSE_STATUS.get(status, '')

    @staticmethod
    def validate_shipping_company_code(shipping_company_code):
        try:
            if len(shipping_company_code) != 4:
                raise serializers.ValidationError(
                    f"[shipping_company_code] {shipping_company_code} is invalid (expected 4-digit number string). "
                    f"(parameter.shipping_company_code)")

            delivery_url = DeliveryUrl.objects.get(no=shipping_company_code)
            return "{:04d}".format(int(delivery_url.no))
        except DeliveryUrl.DoesNotExist:
            raise serializers.ValidationError('[shipping_company_code] is invalid. (parameter.shipping_company_code)')

    class Meta:
        model = OrderProduct
        fields = ["status", "status_additional_info", "tracking_no", "shipping_company_code"] 


class OrderShipmentRetrieveAfterSaveSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(default=1, read_only=True, help_text='Shop number')
    shipping_code = serializers.SerializerMethodField(help_text='Shipping code')
    order_id = serializers.CharField(source='ono', help_text='Order ID')
    status = serializers.SerializerMethodField(help_text='Shipping status')
    tracking_no = serializers.CharField(source='dlv_code', read_only=True, default=None, help_text='Tracking number')
    shipping_company_code = serializers.SerializerMethodField(help_text='Shipping company code')
    order_item_code = serializers.SerializerMethodField(default=None, help_text='Order item code')

    # @extend_schema_field({'type': 'string'})
    # def get_shipping_code(self, obj):
    #     return self.context['shipping_code']
    @extend_schema_field({'type': 'string'})
    def get_shipping_code(self, obj):
        order_items = OrderProduct.objects.filter(ono=obj.ono).order_by('no')
        dlv_code_group = OrderProduct.objects.filter(ono=obj.ono).values_list('dlv_code', flat=True).distinct()
        dlv_code_index = list(dlv_code_group).index(obj.dlv_code)
        return f"D-{obj.ono}-{dlv_code_index:02d}"

    @extend_schema_field({'type': 'string'})
    def get_status(self, obj):
        return CONST_ORDER_SHIPMENT_STATUS.get(obj.status, 'standby')

    @extend_schema_field({'type': 'string'})
    def get_order_item_code(self, obj):
        return f"{obj.ono}-{obj.no:02d}"

    @extend_schema_field({'type': 'string'})
    def get_shipping_company_code(self, obj):
        if obj.dlv_no is None:
            return None
        return "{:04d}".format(int(obj.dlv_no))

    class Meta:
        model = OrderProduct
        fields = [
            "shop_no", "shipping_code", "order_id", "status", "tracking_no", "shipping_company_code", "order_item_code"
        ]

