from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from products.models.products_variants_models import ErpComplexOption
from products.utils.utils import variants_field, variants_embed_field
from utils.base_serializer import BaseModelSerializer, BaseSerializer, CustomBooleanField, CustomFloatField


@extend_schema_field(OpenApiTypes.STR)
class CustomBooleanSellingVariantField(serializers.Field):
    def to_representation(self, value):
        return "T" if value in ("Y", "L") else "F"

    def to_internal_value(self, data):
        if data not in ("T", "F"):
            raise serializers.ValidationError(f'[{self.inpfname}] is invalid. (parameter.{self.inpfname})')
        return "Y" if data == "T" else "N"

    def __init__(self, *args, inpfname=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.inpfname = inpfname
        self.error_messages = {
            'required': f'[{self.inpfname}] is a required field. (parameter.{self.inpfname})',
            'null': f'[{self.inpfname}] cannot be null. (parameter.{self.inpfname})',
            'blank': f'[{self.inpfname}] cannot be blank. (parameter.{self.inpfname})',
            'invalid': f'[{self.inpfname}] is invalid. (parameter.{self.inpfname})'
        }


class ProductVariantSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(
        read_only=True, default=1,
        help_text="A unique number assigned to a store using the default store language or other languages")
    variant_code = serializers.SerializerMethodField(help_text='Variant code')

    options = serializers.SerializerMethodField(help_text='Options')

    custom_variant_code = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    display = serializers.CharField(  # Not implemented
        read_only=True, default='T')
    selling = CustomBooleanSellingVariantField(
        inpfname='selling', source='force_soldout', help_text='Whether selling')
    # display = serializers.SerializerMethodField(help_text='Whether to display')
    # selling = serializers.SerializerMethodField(help_text='Whether selling')

    additional_amount = serializers.SerializerMethodField(help_text='Additional amount')

    use_inventory = serializers.CharField(read_only=True, default='T', help_text='Use inventory')
    important_inventory = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    inventory_control_type = serializers.CharField(read_only=True, default=None)
    display_soldout = serializers.CharField(read_only=True, default='F')
    quantity = serializers.IntegerField(source='qty', default=0, help_text='Quantity')
    safety_inventory = serializers.IntegerField(source='safe_stock_qty', default=0, help_text='Safety inventory')
    image = serializers.CharField(  # checking ...
        read_only=True, default=None)
    inventories = serializers.SerializerMethodField(help_text="Inventories")
    duplicated_custom_variant_code = serializers.CharField(  # checking ...
        read_only=True, default=None)

    product_no = serializers.IntegerField(
        source='pno', help_text="System assigned code. This code cannot be duplicated.")

    @extend_schema_field({'type': 'string', 'format': 'binary', 'example': None})
    def get_variant_code(self, obj):
        return obj.barcode

    @extend_schema_field({'type': 'string', 'format': 'binary', 'example': []})
    def get_options(self, obj):
        opts = [int(opt) for opt in obj.opts.split('_') if opt != '']

        options_mapping = self.context['options_mapping']

        options = []
        for option in opts:
            option_mapping_item = options_mapping.get(option, {})
            options.append(
                {
                    "name": option_mapping_item.get('name', ''),
                    "value": option_mapping_item.get('value', ''),
                }
            )

        return options

    # @extend_schema_field({'type': 'string', 'format': 'binary', 'example': 'F'})
    # def get_selling(self, obj):
    #     return "T" if self.context['product_stat_mapping'] == 2 else "F"
    #
    # @extend_schema_field({'type': 'string', 'format': 'binary', 'example': 'F'})
    # def get_display(self, obj):
    #     return "F" if self.context['product_stat_mapping'] == 4 else "T"

    @extend_schema_field({'type': 'string', 'format': 'binary', 'exmaple': None})
    def get_additional_amount(self, obj):
        additional_amount = 0

        opts = [int(opt) for opt in obj.opts.split('_') if opt != '']
        options_mapping = self.context['options_mapping']

        for option in opts:
            additional_amount += options_mapping.get(option, {}).get('add_price', 0)

        return f"{additional_amount:.2f}"

    @extend_schema_field({'type': 'string', 'format': 'binary', 'example': {}})
    def get_inventories(self, obj):
        return {
            "shop_no": 1,
            "variant_code": obj.barcode,
            "quantity": obj.qty,
            "use_inventory": "T",
            "important_inventory": "F",
            "inventory_control_type": "F",
            "display_soldout": "F",
            "safety_inventory": obj.safe_stock_qty,
        }

    def __init__(self, *args, **kwargs):
        fields = kwargs.pop("fields", None)
        embed = kwargs.pop("embed", [])

        if fields:
            for item in dict(self.fields):
                if item not in fields and item in variants_field:
                    self.fields.pop(item)

        for item in dict(self.fields):
            if item not in embed and item in variants_embed_field:
                self.fields.pop(item)

        super().__init__(*args, **kwargs)

    class Meta:
        model = ErpComplexOption
        fields = ["shop_no", "variant_code", "options", "custom_variant_code", "display", "selling",
                  "additional_amount", "use_inventory", "important_inventory", "inventory_control_type",
                  "display_soldout", "quantity", "safety_inventory", "image", "inventories",
                  "duplicated_custom_variant_code", "product_no",
                  ]


class ProductVariantOptionsCustomSerializer(BaseSerializer):
    name = serializers.CharField(help_text='Option set name')
    value = serializers.CharField(help_text='Option value')


class ProductVariantCustomSerializer(BaseSerializer):
    shop_no = serializers.IntegerField(
        read_only=True, default=1,
        help_text="A unique number assigned to a store using the default store language or other languages")
    variant_code = serializers.CharField(help_text='Variant code')

    options = ProductVariantOptionsCustomSerializer(many=True, help_text='Options')

    custom_variant_code = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    display = serializers.CharField(read_only=True, default='T')
    selling = CustomBooleanSellingVariantField(
        inpfname='selling', default='Y', help_text='Whether selling')

    additional_amount = CustomFloatField(
        inp_field='additional_amount', default=0, help_text='Additional amount')

    use_inventory = serializers.CharField(read_only=True, default='F', help_text='Use inventory')
    important_inventory = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    inventory_control_type = serializers.CharField(read_only=True, default=None)
    display_soldout = serializers.CharField(read_only=True, default='F')
    quantity = serializers.IntegerField(read_only=True, default=0, help_text='Quantity')
    safety_inventory = serializers.IntegerField(read_only=True, default=0, help_text='Safety inventory')
    image = serializers.CharField(  # checking ...
        read_only=True, default=None)
    inventories = serializers.SerializerMethodField(help_text="Inventories")
    duplicated_custom_variant_code = serializers.CharField(  # checking ...
        read_only=True, default=None)

    product_no = serializers.SerializerMethodField(help_text="System assigned code. This code cannot be duplicated.")

    @extend_schema_field({'type': 'string', 'format': 'binary', 'example': {}})
    def get_inventories(self, data):

        return {
            "shop_no": 1,
            "variant_code": data['variant_code'],
            "quantity": "0",
            "use_inventory": "F",
            "important_inventory": "F",
            "inventory_control_type": "F",
            "display_soldout": "F",
            "safety_inventory": "0",
        }

    @extend_schema_field({'type': 'integer', 'example': 1})
    def get_product_no(self, obj):
        return self.context['product_no']

    def __init__(self, *args, **kwargs):
        fields = kwargs.pop("fields", None)
        embed = kwargs.pop("embed", [])

        if fields:
            for item in dict(self.fields):
                if item not in fields and item in variants_field:
                    self.fields.pop(item)

        for item in dict(self.fields):
            if item not in embed and item in variants_embed_field:
                self.fields.pop(item)

        super().__init__(*args, **kwargs)


class ProductVariantUpdateSerializer(BaseModelSerializer):
    custom_variant_code = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    use_inventory = serializers.CharField(required=False, help_text='Use inventory')
    display = CustomBooleanField(required=False, default='Y', inpfname='display', help_text='Whether to display')
    selling = CustomBooleanField(
        required=False, inpfname='selling', source='force_soldout', help_text='Whether selling')
    # display = CustomBooleanField(required=False, inpfname='display', help_text='Whether to display')
    # selling = CustomBooleanField(required=False, inpfname='selling', help_text='Whether to selling')
    additional_amount = CustomFloatField(  # pending
        inp_field='additional_amount', source='add_price', default=0, help_text='Additional amount')
    quantity = serializers.IntegerField(required=False, source='qty', help_text='Quantity')
    safety_inventory = serializers.IntegerField(required=False, source='safe_stock_qty', help_text='Safety inventory')

    @staticmethod
    def validate_display(display):
        if display == "N":
            raise serializers.ValidationError("[display] cannot set to `F`. (parameter.display)")
        return display

    @staticmethod
    def validate_additional_amount(additional_amount):
        if additional_amount != 0:
            raise serializers.ValidationError(
                "[additional_amount] field cannot be updated, please set default to 0. "
                "(parameter.additional_amount)")
        return additional_amount

    @staticmethod
    def validate_use_inventory(use_inventory):
        if use_inventory != "T":
            raise serializers.ValidationError("[use_inventory] cannot set to `F`. (parameter.use_inventory)")
        return use_inventory

    def validate(self, data):
        if not data:
            raise serializers.ValidationError("Request valid data is required")
        # selling = data.get('selling')
        # display = data.get('display')
        #
        # if (selling and not display) or (not selling and display):
        #     raise serializers.ValidationError("Use both [selling] and [display] or neither. "
        #                                       "(parameter.selling, parameter.display)")
        #
        # if selling == "Y" and display == "Y":
        #     data["stat"] = 2
        # elif selling == "N" and display == "Y":
        #     data["stat"] = 3
        # elif selling == "Y" and display == "N":
        #     data["stat"] = 4
        # elif selling == "N" and display == "N":
        #     data["stat"] = 4
        return data

    def update(self, instance, validated_data):
        instance.qty = validated_data.get('qty', instance.qty)
        instance.safe_stock_qty = validated_data.get('safe_stock_qty', instance.safe_stock_qty)
        instance.force_soldout = validated_data.get('force_soldout', instance.force_soldout)

        product_instance = self.context['product_instance']
        product_instance.stat = validated_data.get('stat', product_instance.stat)
        product_instance.save()
        instance.save()
        return instance

    class Meta:
        model = ErpComplexOption
        fields = ["custom_variant_code", "use_inventory", "display", "selling", "additional_amount", "quantity",
                  "safety_inventory", "additional_amount"]


class ProductVariantBulkUpdateSerializer(BaseModelSerializer):
    variant_code = serializers.CharField(source='barcode', help_text='Variant code')
    custom_variant_code = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    display = CustomBooleanField(required=False, default='Y', inpfname='display', help_text='Whether to display')
    selling = CustomBooleanField(
        required=False, inpfname='selling', source='force_soldout', help_text='Whether selling')
    # display = CustomBooleanField(
    #     required=False, inpfname='display', help_text='Whether to display')
    # selling = CustomBooleanField(
    #     required=False, inpfname='selling', help_text='Whether to selling')
    additional_amount = CustomFloatField(  # pending
        inp_field='additional_amount', source='add_price', default=0, help_text='Additional amount')
    quantity = serializers.IntegerField(required=False, source='qty', help_text='Quantity')
    safety_inventory = serializers.IntegerField(required=False, source='safe_stock_qty', help_text='Safety inventory')

    def validate(self, data):
        # selling = data.get('selling')
        # display = data.get('display')
        #
        # if (selling and not display) or (not selling and display):
        #     raise serializers.ValidationError("Use both [selling] and [display] or neither. "
        #                                       "(parameter.selling, parameter.display)")

        # if selling == "Y" and display =="Y":
        #     data["stat"] = 2
        # elif selling == "N" and display == "Y":
        #     data["stat"] = 3
        # elif selling == "Y" and display == "N":
        #     data["stat"] = 4
        # elif selling == "N" and display == "N":
        #     data["stat"] = 4
        return data

    @staticmethod
    def validate_display(display):
        if display == "N":
            raise serializers.ValidationError("[display] cannot set to `F`. (parameter.display)")

        return display

    @staticmethod
    def validate_additional_amount(additional_amount):
        if additional_amount != 0:
            raise serializers.ValidationError(
                "[additional_amount] field cannot be updated, please set default to 0. "
                "(parameter.additional_amount)")
        return additional_amount

    def validate_variant_code(self, variant_code):
        if not ErpComplexOption.objects.filter(barcode=variant_code, pno=self.context['product_no']).exists():
            raise serializers.ValidationError("Product variant not found. (parameter.variant_code)")
        return variant_code

    def update(self, instance, validated_data):
        instance.qty = validated_data.get('qty', instance.qty)
        instance.safe_stock_qty = validated_data.get('safe_stock_qty', instance.safe_stock_qty)
        instance.force_soldout = validated_data.get('force_soldout', instance.force_soldout)
        instance.save()
        return instance

    class Meta:
        model = ErpComplexOption
        fields = [
            "variant_code", "custom_variant_code", "display", "selling", "quantity", "safety_inventory",
            "additional_amount"
        ]


class DeleteProductVariantDataSerializer(BaseSerializer):
    product_no = serializers.IntegerField(
        default=16, help_text="System assigned code. This code cannot be duplicated.")
    variant_code = serializers.CharField(default="P000000P000A", help_text='Variant code')
