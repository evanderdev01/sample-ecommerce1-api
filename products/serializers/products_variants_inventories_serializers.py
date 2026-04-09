# products_variants_inventories_serializers.py
from rest_framework import serializers
from products.models.products_variants_models import ErpComplexOption
from products.models.products_models import WmConfig
from utils.base_serializer import CustomBooleanField


class ProductInventorySerializer(serializers.ModelSerializer):
    shop_no = serializers.IntegerField(default=1)
    variant_code = serializers.CharField(source='barcode', read_only=True)
    use_inventory = CustomBooleanField(inpfname='use_inventory', default='Y', help_text='Whether use inventory')
    important_inventory = serializers.CharField(default='A')
    inventory_control_type = serializers.SerializerMethodField(allow_null=True)
    display_soldout = CustomBooleanField( # Not implemented
        inpfname='display_soldout', default='Y', help_text='Whether to display "Out of stock"')
    quantity = serializers.IntegerField(source='qty', allow_null=True)
    safety_inventory = serializers.IntegerField(source='safe_stock_qty', allow_null=True)
    origin_code = serializers.CharField(default=None, allow_null=True)

    class Meta:
        model = ErpComplexOption
        fields = [
            'shop_no', 'variant_code', 'use_inventory', 'important_inventory',
            'inventory_control_type', 'display_soldout', 'quantity',
            'safety_inventory', 'origin_code'
        ]

    # def get_use_inventory(self, obj):
    #     return 'T' if obj.complex_no != 0 else 'F'

    def get_inventory_control_type(self, obj):
        try:
            wm_config = WmConfig.objects.filter(name='erp_timing').first()
            return 'A' if wm_config and wm_config.value == '1' else 'B'
        except WmConfig.DoesNotExist:
            return 'B'

    # def to_representation(self, instance):
    #     representation = super().to_representation(instance)
    #     if instance.barcode != self.context.get('variant_code', ''):
    #         representation['use_inventory'] = 'F'
    #         representation['quantity'] = None
    #         representation['safety_inventory'] = None
    #     return representation


class ProductInventoryUpdateSerializer(ProductInventorySerializer):
    inventory_control_type = serializers.CharField(help_text='Inventory control type')
    def validate_use_inventory(self, use_inventory):
        if use_inventory != 'Y':
            raise serializers.ValidationError('[use_inventory] have to be `T`. (parameter.use_inventory) ')
        return use_inventory

    def validate_inventory_control_type(self, inventory_control_type):
        if inventory_control_type not in ('A', 'B'):
            raise serializers.ValidationError('[inventory_control_type] have to be `A` or `B`')
        return inventory_control_type

    def validate_quantity(self, quantity):
        if quantity < 0:
            raise serializers.ValidationError("[quantity] cannot less than 0. (parameter.quantity)")
        return quantity

    def validate_safety_inventory(self, safety_inventory):
        if safety_inventory < 0:
            raise serializers.ValidationError("[safety_inventory] cannot less than 0. (parameter.safety_inventory)")
        return safety_inventory

    def validate_important_inventory(self, important_inventory):
        if important_inventory != 'A':
            raise serializers.ValidationError(
                "[important_inventory] have to be `A`. (parameter.important_inventory)")

        return important_inventory

    def validate_display_soldout(self, display_soldout):
        if display_soldout != 'Y':
            raise serializers.ValidationError(
                "[display_soldout] have to be `T`. (parameter.display_soldout]"
            )
        return display_soldout

    def validate_origin_code(self, origin_code):
        if origin_code is not None:
            raise serializers.ValidationError('Cannot set [origin_code] default to null (parameter.origin_code)')
        return origin_code

    class Meta:
        model = ErpComplexOption
        fields = [
            'shop_no', 'variant_code', 'use_inventory', 'important_inventory',
            'inventory_control_type', 'display_soldout', 'quantity',
            'safety_inventory', 'origin_code'
        ]