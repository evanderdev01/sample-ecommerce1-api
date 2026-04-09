from itertools import product
from django.utils import timezone
from drf_spectacular.utils import extend_schema_field
from categories.models import Category
from products.models.products_filed_models import ProductFiled
from products.models.products_models import Product, ProductIcon, ProductLink, ProductRefprd, WmConfig
from products.models.products_options_models import ProductOptionSet, ProductOptionItem, ProductOptionColorchip
from rest_framework import serializers

from products.models.products_variants_models import ErpComplexOption
from products.serializers.products_options_serializers import ProductOptionSerializer
from products.serializers.products_variants_serializers import ProductVariantSerializer, ProductVariantCustomSerializer
from products.utils.utils import generate_product_hash, generate_product_code, products_field, products_embed_fields, \
    products_resource_field, generate_barcode
import datetime
from utils.base_serializer import (
    UnixTimestampField, BaseModelSerializer, BaseSerializer, CustomFloatField, CustomListSerializer, CustomCharField,
    CustomBooleanField
)


# class CommonInfoSerializer(serializers.ModelSerializer):
#     value = serializers.CharField(default='', allow_blank=True, allow_null=True)
#     is_default = serializers.CharField(default='N', allow_null=True, allow_blank=True,
#                                        help_text="Whether it is default value")
#
#     def validate_is_default(self, is_default):
#         if is_default not in ('T', 'F'):
#             raise serializers.ValidationError(
#                 f'[{self.inpfname}.is_default] is invalid. (parameter.{self.inpfname}.is_default)')
#         return is_default
#
#     def __init__(self, *args, **kwargs):
#         value_source = kwargs.pop('source', None)
#         value_help_text = kwargs.pop('help_text', None)
#         self.inpfname = kwargs.pop('inpname', '')
#         super().__init__(*args, **kwargs)
#         if value_source:
#             self.fields['value'].source = value_source
#         if value_help_text:
#             self.fields['value'].help_text = value_help_text
#
#         for field in self.fields:  # iterate over the serializer fields
#             self.fields[field].error_messages[
#                 'required'] = f'[{self.inpfname}.{field}] is a required field. (parameter.{self.inpfname}.{field})'
#             self.fields[field].error_messages[
#                 'blank'] = f'[{self.inpfname}.{field}] cannot be blank. (parameter.{self.inpfname}.{field})'
#             self.fields[field].error_messages[
#                 'null'] = f'[{self.inpfname}.{field}] cannot be null. (parameter.{self.inpfname}.{field})'
#             self.fields[field].error_messages[
#                 'invalid'] = f'[{self.inpfname}.{field}] is invalid. (parameter.{self.inpfname}.{field})'
#
#     def validate(self, data):
#         return data['value'] if data['is_default'] == 'F' else 'default'
#
#     class Meta:
#         model = Product
#         fields = ['value', 'is_default']


class ProductSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(
        read_only=True, default=1,
        help_text="A unique number assigned to a store using the default store language or other languages")
    product_no = serializers.IntegerField(
        read_only=True, source="no",
        help_text="System assigned code. This code cannot be duplicated.")
    # hash = serializers.CharField(
    #     required=False, allow_null=True, allow_blank=True, max_length=32, help_text="Hash value of product",
    #     error_messages={'max_length': '[hash] cannot have more than 32 characters. (parameter.hash)'})
    # product_auto_code = CustomBooleanField(inpfname='product_auto_code', default='N', write_only=True,
    #                                        help_text="Whether to automatically assign product code")

    product_code = serializers.CharField(
        read_only=True, source="code", max_length=30,
        error_messages={'max_length': '[product_code] cannot have more than 30 characters. (parameter.product_code)'},
        help_text="System assigned code. This code cannot be duplicated.")
    custom_product_code = serializers.CharField(
        read_only=True, source="code", help_text="""Custom product code
        
You may assign this code manually in case of stock management or other reasons.""")

    internal_product_name = serializers.CharField(
        required=False, allow_blank=True, allow_null=True,
        source="name_referer", default='', max_length=200, help_text='Product name for reference only',
        error_messages={'max_length': '[internal_product_name] cannot have more than 200 characters. '
                                      '(parameter.internal_product_name)'})

    product_name = serializers.CharField(
        source="name", max_length=200,
        error_messages={'max_length': '[product_name] cannot have more than 200 characters. (parameter.product_name)'},
        help_text="Name of product. Basic information to search the product and seperate each product. "
                  "You may input this with HTML.")

    # seller = serializers.CharField(
    #     required=False, allow_null=True, allow_blank=True, help_text="Seller", max_length=100,
    #     error_messages={'max_length': '[seller] cannot have more than 100 characters. (parameter.seller)'})

    eng_product_name = serializers.CharField(  # not implemented
        read_only=True, default=None, help_text="""English name of product

English name of product. Necessary when shipping to abroad.""")

    # prd_type = serializers.CharField(default="1", help_text="""Product type
    #
    # 1: Normal product
    # 4: Product has set.
    # 7: Exclusive product""")

    supply_product_name = serializers.CharField(
        source='origin_name', required=False, allow_null=True, allow_blank=True, help_text="Origin name", max_length=255,
        error_messages={'max_length': '[supply_product_name] cannot have more than 255 characters. '
                                      '(parameter.supply_product_name)'})

    model_name = serializers.CharField(  # not implemented
        read_only=True, default=None
    )

    price_excluding_tax = serializers.FloatField(  # not implemented
        read_only=True, default=None)

#     stat = serializers.IntegerField(default=2, help_text="""Product status
#
# 1. Deleted
# 2. Normal
# 3. Sold out
# 4. Hidden""")

    # hit_view = serializers.IntegerField(default=0, help_text="Views")
    # hit_order = serializers.IntegerField(default=0, help_text="Number of orders")
    # hit_sales = serializers.IntegerField(default=0, help_text="Number of sales")
    # hit_wish = serializers.IntegerField(default=0, help_text="Number of interests")
    # hit_cart = serializers.IntegerField(default=0, help_text="Put in a shopping cart")

    price = CustomFloatField(inp_field='price', source='sell_prc',help_text="""Product price

Selling price. Price that before applying coupon or other benefits.""")

    supply_price = CustomFloatField(inp_field='supply_price', source='origin_prc',
                                    help_text="Product supply price")

    display = serializers.SerializerMethodField(help_text="Display status")
    selling = serializers.SerializerMethodField(help_text="Selling status")

    product_condition = serializers.CharField(  # not implemented
        read_only=True, default=None)
    product_used_month = serializers.CharField(  # not implemented
        read_only=True, default=None)

    summary_description = serializers.CharField(
        required=False, source="content1", allow_null=True, allow_blank=True,
        max_length=255,
        error_messages={
            'max_length': '[summary_description] cannot have more than 255 characters. (parameter.summary_description)'},
        help_text="Summary description of product. Can Exposed at product display screen. You may input description "
                  "with HTML.")

    margin_rate = serializers.CharField(  # not implemented
        read_only=True, default=None)

    tax_calculation = serializers.CharField(  # not implemented
        read_only=True, default=None)

    tax_type = serializers.SerializerMethodField(help_text="""Taxation category

Tax type information of product.""")

    tax_rate = serializers.CharField(  # not implemented
        read_only=True, default=None)

    price_content = serializers.CharField(
        required=False, allow_null=True, allow_blank=True, source='sell_prc_consultation', max_length=150,
        error_messages={
            'max_length': '[price_content] cannot have more than 150 characters. (parameter.price_content)'},
        help_text="""Alternative phrase of the selling price

Price will be replaced by this text when sold-out or unavailable for some reasons.""")

    buy_limit_by_product = serializers.CharField(  # not implemented
        read_only=True, default=None)
    buy_limit_type = serializers.CharField(  # not implemented
        read_only=True, default=None)
    buy_group_list = serializers.CharField(  # not implemented
        read_only=True, default=None)
    buy_member_id_list = serializers.CharField(  # not implemented
        read_only=True, default=None)
    repurchase_restriction = serializers.CharField(  # not implemented
        read_only=True, default=None)
    single_purchase_restriction = serializers.CharField(  # not implemented
        read_only=True, default=None)
    buy_unit_type = serializers.CharField(  # not implemented
        read_only=True, default=None)
    buy_unit = serializers.CharField(  # not implemented
        read_only=True, default=None)
    order_quantity_limit_type = serializers.CharField(  # not implemented
        read_only=True, default=None)

    minimum_quantity = serializers.CharField(
        required=False, source="min_ord", allow_blank=True, allow_null=True, default="1",
        help_text="""Minimum quantity per purchase

Minimum quantity per purchase. Customer cannot buy the product below the minimum quantity.""")
    maximum_quantity = serializers.CharField(
        required=False, source="max_ord", allow_blank=True, allow_null=True, default="0",
        help_text="""Maximum quantity per purchase

Maximum quantity per purchase. Customer cannot buy the product above the maximum quantity.

If the maximum order quantity is "no limit", it is displayed as "0".""")
    # maximum_quantity_member = serializers.IntegerField(
    #     required=False, source='max_ord_mem', allow_null=True,
    #     help_text="Maximum order limit per member")

    points_by_product = serializers.CharField(  # not implemented
        read_only=True, default=None)
    points_setting_by_payment = serializers.CharField(  # not implemented
        read_only=True, default=None)
    points_amount = serializers.CharField(  # not implemented
        read_only=True, default=None)
    except_member_points = serializers.CharField(  # not implemented
        read_only=True, default=None)
    product_volume = serializers.CharField(  # not implemented
        read_only=True, default=None)
    adult_certification = serializers.CharField(  # not implemented
        read_only=True, default=None)

    # updir = serializers.CharField(
    #     required=False, help_text="Image path", max_length=25,
    #     error_messages={'max_length': '[updir] cannot have more than 25 characters. (parameter.updir)'})
    #
    # upfile1 = serializers.CharField(
    #     required=False, allow_null=True, allow_blank=True, help_text="Enlarge image", max_length=40,
    #     error_messages={'max_length': '[upfile1] cannot have more than 40 characters. (parameter.upfile1)'})
    # upfile2 = serializers.CharField(
    #     required=False, allow_null=True, allow_blank=True, help_text="Detailed basic image", max_length=40,
    #     error_messages={'max_length': '[upfile2] cannot have more than 40 characters. (parameter.upfile2)'})
    # upfile3 = serializers.CharField(
    #     required=False, allow_null=True, allow_blank=True, help_text="Product list image", max_length=40,
    #     error_messages={'max_length': '[upfile3] cannot have more than 40 characters. (parameter.upfile3)'})
    # upfile4 = serializers.CharField(
    #     required=False, allow_null=True, allow_blank=True, help_text="Additional image", max_length=40,
    #     error_messages={'max_length': '[upfile4] cannot have more than 40 characters. (parameter.upfile4)'})
    #
    # images = serializers.SerializerMethodField(required=False, help_text="Full upfile url")

    detail_image = serializers.SerializerMethodField(help_text="Detail image")
    list_image = serializers.SerializerMethodField(required=False, help_text="List image")

    tiny_image = serializers.CharField(  # not implemented
        read_only=True, default=None)

    small_image = serializers.CharField(  # not implemented
        read_only=True, default=None)

    additional_image = serializers.SerializerMethodField(help_text="Additional image")

    manufacturer_code = serializers.CharField(  # not implemented
        read_only=True, default=None)
    trend_code = serializers.CharField(  # not implemented
        read_only=True, default=None)
    brand_code = serializers.CharField(  # not implemented
        read_only=True, default=None)

    supplier_code = serializers.CharField(
        required=False, allow_null=True, allow_blank=True, source='seller_idx', help_text="""Supplier code

Code uses for designate specific supplier. This code generated automatically when register a new supplier.""")

    made_date = serializers.SerializerMethodField(help_text="""Date of manufacture

Date of manufacture of the product.""")
    release_date = serializers.CharField(  # not implemented
        read_only=True, default=None)
    expiration_date = serializers.CharField(  # not implemented
        read_only=True, default=None)
    origin_classification = serializers.CharField(  # not implemented
        read_only=True, default=None)

    origin_place_no = serializers.IntegerField(
        required=False, allow_null=True, source='ori_no',
        help_text="""Origin place no

List the origin number List all Origin by API \n
If origin_classification is F (domestic), it is possible to enter origin only if foreign (foreign) is "F". \n
If origin_classification is T (overseas), it is possible to enter origin only if foreign (foreign) is "T".""")

    origin_place_value = serializers.CharField(  # not implemented
        read_only=True, default=None)
    made_in_code = serializers.SerializerMethodField(help_text="Made in code")
    icon_show_period = serializers.CharField(  # not implemented
        read_only=True, default=None)

    hscode = serializers.CharField(
        required=False, source="hs_code", allow_null=True, allow_blank=True, max_length=15,
        error_messages={'max_length': '[hscode] cannot have more than 15 characters. (parameter.hscode)'},
        help_text="""HS code

HS code used for customs duties when shipped overseas. Must enter the correct number for international shipment 
clearance.

※ HScode : The Harmonized Commodity Description and Coding System, also known as the Harmonized System (HS) of 
tariff nomenclature is an internationally standardized system of names and numbers to classify traded products. 
It came into effect in 1988 and has since been developed and maintained by the World Customs Organization (WCO) 
(formerly the Customs Co-operation Council), an independent intergovernmental organization based in Brussels, 
Belgium, with over 200 member countries.""")
    product_weight = CustomFloatField(
        inp_field="product_weight", source="weight", allow_null=True, required=False,
        help_text="""Weight of product

Weight of whole product. Total weight including product, box, and packing weight is necessary for shipping.""")

    product_material = serializers.SerializerMethodField(help_text="""Material of product

The material of the item. You should enter each material and percentage of composing material if the product 
is has a multiple material.""")

    created_date = UnixTimestampField(
        source="reg_date", required=False, allow_null=True, read_only=True,
        help_text="""Created date

Date when product registered.""")
    updated_date = UnixTimestampField(
        source="edt_date", required=False, allow_null=True, read_only=True,
        help_text="""Updated date

Date when product modified.""")

    english_product_material = serializers.CharField(  # not implemented
        read_only=True, default=None)
    cloth_fabric = serializers.CharField(  # not implemented
        read_only=True, default=None)
    approve_status = serializers.CharField(  # not implemented
        read_only=True, default=None)

    sold_out = serializers.SerializerMethodField(help_text="""Whether sold out or stock is available

T: Out-of-stock
F: No out-of-stock""")

    use_naverpay = serializers.CharField(  # checking
        read_only=True, default=None)

    naverpay_type = serializers.CharField(  # not implemented
        read_only=True, default=None)

    use_kakaopay = CustomBooleanField(
        inpfname='use_kakaopay', allow_null=True, required=False, source='use_talkstore',
        help_text="""Whether to use Kakao Pay

T: Used
F: Not used""")

    retail_price = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    classification_code = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    shipping_area = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    additional_price = serializers.CharField(  # not implemented
        read_only=True, default=None)
    clearance_category_eng = serializers.CharField(  # not implemented
        read_only=True, default=None)
    clearance_category_kor = serializers.CharField(  # not implemented
        read_only=True, default=None)
    clearance_category_code = serializers.CharField(  # not implemented
        read_only=True, default=None)
    exposure_limit_type = serializers.CharField(  # not implemented
        read_only=True, default=None)
    exposure_group_list = serializers.CharField(  # not implemented
        read_only=True, default=None)
    set_product_type = serializers.CharField(  # not implemented
        read_only=True, default=None)

    shipping_fee_by_product = CustomBooleanField(
        inpfname='shipping_fee_by_product', source='dlv_alone', default='N', required=False,
        help_text="""Shipping fee by product

Set whether shipping fee will be charged separately or commonly.
If this set as FALSE, shipping fee will be charged commonly.

T: Used
F: Not used""")
    shipping_fee_type = serializers.SerializerMethodField(help_text="""Shipping charge

(When using 'Shipping charge individually') Type of shipping charge.""")

    main = serializers.CharField(  # not implemented
        read_only=True, default=None)
    market_sync = serializers.CharField(  # not implemented
        read_only=True, default=None)
    product_bundle = serializers.SerializerMethodField(help_text="""Product bundle

T: Use
F: Do not use""")

    options = serializers.SerializerMethodField(help_text="Product options embed")
    variants = serializers.SerializerMethodField(help_text="Product variants embed")

    def __init__(self, *args, **kwargs):
        fields = kwargs.pop("fields", [])
        embed = kwargs.pop("embed", [])

        if fields:
            for item in dict(self.fields):
                if item not in fields and item in products_field:
                    self.fields.pop(item)

        for item in dict(self.fields):
            if item not in embed and item in products_embed_fields:
                self.fields.pop(item)

        super().__init__(*args, **kwargs)

    # @extend_schema_field({'type': "string", 'format': 'binary',
    #                       'example': {"1": None, "2": None, "3": None, "4": None}})
    # def get_images(self, obj):
    #     images_detail = {
    #         "1": 'https://example.com/media/' + obj.updir + "/" + obj.upfile1
    #         if obj.updir and obj.upfile1 else None,
    #         "2": 'https://example.com/media/' + obj.updir + "/" + obj.upfile2
    #         if obj.updir and obj.upfile2 else None,
    #         "3": 'https://example.com/media/' + obj.updir + "/" + obj.upfile3
    #         if obj.updir and obj.upfile3 else None,
    #         "4": 'https://example.com/media/' + obj.updir + "/" + obj.upfile4
    #         if obj.updir and obj.upfile4 else None,
    #     }
    #     return images_detail

    # @staticmethod
    # def validate_prd_type(prd_type):
    #     if prd_type:
    #         if prd_type not in ("1", "4", "7"):
    #             raise serializers.ValidationError('[prd_type] is invalid. (parameter.prd_type)')
    #     return prd_type

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_display(self, obj):
        return 'F' if obj.stat == 4 else 'T'

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_sold_out(self, obj):
        return 'T' if obj.stat == 3 else 'F'

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_selling(self, obj):
        return 'T' if obj.stat == 2 else 'F'

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_tax_type(self, obj):
        return 'B' if obj.tax_free == 'Y' else 'A'

    @extend_schema_field({'type': 'string', 'example': None})
    def get_detail_image(self, obj):
        return 'https://example.com/media/' + obj.updir + "/" + obj.upfile2 if obj.updir and obj.upfile2 else None

    @extend_schema_field({'type': 'string', 'example': None})
    def get_list_image(self, obj):
        return 'https://example.com/media/' + obj.updir + "/" + obj.upfile3 if obj.updir and obj.upfile3 else None

    @extend_schema_field({'type': 'string', 'example': None})
    def get_additional_image(self, obj):
        return 'https://example.com/media/' + obj.updir + "/" + obj.upfile4 if obj.updir and obj.upfile4 else None

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_shipping_fee_type(self, obj):
        if obj.free_delivery == 'Y':
            return 'T'
        if obj.delivery_set == 1:
            return 'R'
        return None

    @extend_schema_field({'type': 'string', 'example': None})
    def get_product_material(self, obj):
        return self.context['product_filed_mapping'].get((obj.no, 2), None)

    @extend_schema_field({'type': 'string', 'example': None})
    def get_made_in_code(self, obj):
        return self.context['product_filed_mapping'].get((obj.no, 6), None)

    @extend_schema_field({'type': 'string', 'example': None})
    def get_made_date(self, obj):
        return self.context['product_filed_mapping'].get((obj.no, 8), None)

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_product_bundle(self, obj):
        return 'T' if obj.prd_type == 4 else 'F'

    @extend_schema_field({'type': 'string', 'example': None})
    def get_options(self, obj):
        queryset = ProductOptionItem.objects.filter(pno=obj.no)
        chip_idx = queryset.values_list('chip_idx', flat=True).distinct()

        option_set = ProductOptionSet.objects.filter(pno=obj.no).values()
        option_set_mapping = {}
        additional_option_set_mapping = {}

        opt_color_chip = ProductOptionColorchip.objects.filter(no__in=chip_idx).values(
            'no', 'code', "name", "updir", "upfile1")
        opt_color_chip_mapping = {chip['no']: chip for chip in opt_color_chip}

        for opt in option_set:
            if opt['otype'] not in ('4A', '4B'):
                option_set_mapping[(opt['no'])] = opt
            else:
                additional_option_set_mapping[(opt['no'])] = opt

        serializer = ProductOptionSerializer(
            queryset,
            context={
                'product_no': obj.no,
                'option_set_mapping': option_set_mapping,
                'opt_color_chip_mapping': opt_color_chip_mapping,
                'additional_option_set_mapping': additional_option_set_mapping
            })

        return serializer.data

    @extend_schema_field({'type': 'string', 'example': None})
    def get_variants(self, obj):
        option_items = ProductOptionItem.objects.filter(pno=obj.no).values('no', 'opno', 'iname', 'add_price')

        option_sets = ProductOptionSet.objects.filter(
            pno=obj.no).values('no', 'name')

        option_set_mapping = {option['no']: option['name'] for option in option_sets}
        options = []
        for item in option_items:
            options.append({
                'no': item['no'],
                'name': option_set_mapping[item['opno']],
                'value': item['iname'],
                'add_price': item['add_price'],
            })

        options_mapping = {option.pop('no'): option for option in options}

        if obj.ea_type == "1":

            queryset = ErpComplexOption.objects.filter(pno=obj.no)

            serializer = ProductVariantSerializer(
                queryset, many=True,
                context={
                    'options_mapping': options_mapping,
                    'product_stat_mapping': obj.stat
                })
        else:

            option_items_lists = [ProductOptionItem.objects.filter(opno=option_set['no']).order_by('no')
                                  for option_set in option_sets]

            if len(option_items_lists) > 1:
                combinations = list(product(*option_items_lists))
            else:
                combinations = [(item,) for item_list in option_items_lists for item in item_list]

            variants = []
            for combo in combinations:
                variant_code_parts = [obj.no] + [item.no for item in combo]
                variant_code = '-'.join(map(str, variant_code_parts))
                additional_amount = sum([item.add_price for item in combo])

                variants.append({
                    'variant_code': variant_code,
                    'options': [options_mapping[item.no] for item in combo],
                    'additional_amount': additional_amount
                })

            if not combinations:
                variants.append({
                    'variant_code': f"{obj.no}",
                    'options': None,
                })
            serializer = ProductVariantCustomSerializer(
                data=variants, many=True,
                context={'product_no': obj.no})
            serializer.is_valid()
        return serializer.data

    # @staticmethod
    # def validate_stat(stat):
    #     if stat not in (1, 2, 3, 4):
    #         raise serializers.ValidationError('[stat] is invalid. (parameter.stat)')
    #
    #     return stat

    class Meta:
        model = Product
        fields = products_field + products_embed_fields


class ProductResourceSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(
        read_only=True, default=1,
        help_text="A unique number assigned to a store using the default store language or other languages")
    product_no = serializers.IntegerField(
        read_only=True, source="no",
        help_text="System assigned code. This code cannot be duplicated.")

    product_code = serializers.CharField(
        read_only=True, source="code", max_length=30,
        error_messages={'max_length': '[product_code] cannot have more than 30 characters. (parameter.product_code)'},
        help_text="System assigned code. This code cannot be duplicated.")
    custom_product_code = serializers.CharField(
        read_only=True, source="code", help_text="""Custom product code

You may assign this code manually in case of stock management or other reasons.""")

    internal_product_name = serializers.CharField(
        required=False, allow_blank=True, allow_null=True,
        source="name_referer", default='', max_length=200, help_text='Product name for reference only',
        error_messages={'max_length': '[internal_product_name] cannot have more than 200 characters. '
                                      '(parameter.internal_product_name)'})

    product_name = serializers.CharField(
        source="name", max_length=200,
        error_messages={'max_length': '[product_name] cannot have more than 200 characters. (parameter.product_name)'},
        help_text="Name of product. Basic information to search the product and seperate each product. "
                  "You may input this with HTML.")

    eng_product_name = serializers.CharField(  # not implemented
        read_only=True, default=None, help_text="""English name of product

English name of product. Necessary when shipping to abroad.""")

    supply_product_name = serializers.CharField(
        source='origin_name', required=False, allow_null=True, allow_blank=True, help_text="Origin name",
        max_length=255,
        error_messages={'max_length': '[supply_product_name] cannot have more than 255 characters. '
                                      '(parameter.supply_product_name)'})

    model_name = serializers.CharField(  # not implemented
        read_only=True, default=None
    )

    price_excluding_tax = serializers.FloatField(  # not implemented
        read_only=True, default=None)

    price = CustomFloatField(inp_field='price', source='sell_prc', help_text="""Product price

Selling price. Price that before applying coupon or other benefits.""")

    supply_price = CustomFloatField(inp_field='supply_price', source='origin_prc',
                                    help_text="Product supply price")

    display = serializers.SerializerMethodField(help_text="Display status")
    selling = serializers.SerializerMethodField(help_text="Selling status")

    product_condition = serializers.CharField(  # not implemented
        read_only=True, default=None)
    product_used_month = serializers.CharField(  # not implemented
        read_only=True, default=None)

    summary_description = serializers.CharField(
        required=False, source="content1", allow_null=True, allow_blank=True,
        max_length=255,
        error_messages={
            'max_length': '[summary_description] cannot have more than 255 characters. (parameter.summary_description)'},
        help_text="Summary description of product. Can Exposed at product display screen. You may input description "
                  "with HTML.")

    margin_rate = serializers.CharField(  # not implemented
        read_only=True, default=None)

    tax_calculation = serializers.CharField(  # not implemented
        read_only=True, default=None)

    tax_type = serializers.SerializerMethodField(help_text="""Taxation category

Tax type information of product.""")

    tax_rate = serializers.CharField(  # not implemented
        read_only=True, default=None)

    price_content = serializers.CharField(
        required=False, allow_null=True, allow_blank=True, source='sell_prc_consultation', max_length=150,
        error_messages={
            'max_length': '[price_content] cannot have more than 150 characters. (parameter.price_content)'},
        help_text="""Alternative phrase of the selling price

Price will be replaced by this text when sold-out or unavailable for some reasons.""")

    buy_limit_by_product = serializers.CharField(  # not implemented
        read_only=True, default=None)
    buy_limit_type = serializers.CharField(  # not implemented
        read_only=True, default=None)
    buy_group_list = serializers.CharField(  # not implemented
        read_only=True, default=None)
    buy_member_id_list = serializers.CharField(  # not implemented
        read_only=True, default=None)
    repurchase_restriction = serializers.CharField(  # not implemented
        read_only=True, default=None)
    single_purchase_restriction = serializers.CharField(  # not implemented
        read_only=True, default=None)
    buy_unit_type = serializers.CharField(  # not implemented
        read_only=True, default=None)
    buy_unit = serializers.CharField(  # not implemented
        read_only=True, default=None)
    order_quantity_limit_type = serializers.CharField(  # not implemented
        read_only=True, default=None)

    minimum_quantity = serializers.CharField(
        required=False, source="min_ord", allow_blank=True, allow_null=True, default="1",
        help_text="""Minimum quantity per purchase

Minimum quantity per purchase. Customer cannot buy the product below the minimum quantity.""")
    maximum_quantity = serializers.CharField(
        required=False, source="max_ord", allow_blank=True, allow_null=True, default="0",
        help_text="""Maximum quantity per purchase

Maximum quantity per purchase. Customer cannot buy the product above the maximum quantity.

If the maximum order quantity is "no limit", it is displayed as "0".""")

    points_by_product = serializers.CharField(  # not implemented
        read_only=True, default=None)
    points_setting_by_payment = serializers.CharField(  # not implemented
        read_only=True, default=None)
    points_amount = serializers.CharField(  # not implemented
        read_only=True, default=None)
    except_member_points = serializers.CharField(  # not implemented
        read_only=True, default=None)
    product_volume = serializers.CharField(  # not implemented
        read_only=True, default=None)
    adult_certification = serializers.CharField(  # not implemented
        read_only=True, default=None)

    detail_image = serializers.SerializerMethodField(help_text="Detail image")
    list_image = serializers.SerializerMethodField(required=False, help_text="List image")

    tiny_image = serializers.CharField(  # not implemented
        read_only=True, default=None)

    small_image = serializers.CharField(  # not implemented
        read_only=True, default=None)

    additional_image = serializers.SerializerMethodField(help_text="Additional image")

    manufacturer_code = serializers.CharField(  # not implemented
        read_only=True, default=None)
    trend_code = serializers.CharField(  # not implemented
        read_only=True, default=None)
    brand_code = serializers.CharField(  # not implemented
        read_only=True, default=None)

    supplier_code = serializers.CharField(
        required=False, allow_null=True, allow_blank=True, source='seller_idx', help_text="""Supplier code

Code uses for designate specific supplier. This code generated automatically when register a new supplier.""")

    made_date = serializers.SerializerMethodField(help_text="""Date of manufacture

Date of manufacture of the product.""")
    release_date = serializers.CharField(  # not implemented
        read_only=True, default=None)
    expiration_date = serializers.CharField(  # not implemented
        read_only=True, default=None)
    origin_classification = serializers.CharField(  # not implemented
        read_only=True, default=None)

    origin_place_no = serializers.IntegerField(
        required=False, allow_null=True, source='ori_no',
        help_text="""Origin place no

List the origin number List all Origin by API
If origin_classification is F (domestic), it is possible to enter origin only if foreign (foreign) is "F".
If origin_classification is T (overseas), it is possible to enter origin only if foreign (foreign) is "T".""")

    origin_place_value = serializers.CharField(  # not implemented
        read_only=True, default=None)
    made_in_code = serializers.SerializerMethodField(help_text="Made in code")
    icon_show_period = serializers.CharField(  # not implemented
        read_only=True, default=None)

    hscode = serializers.CharField(
        required=False, source="hs_code", allow_null=True, allow_blank=True, max_length=15,
        error_messages={'max_length': '[hscode] cannot have more than 15 characters. (parameter.hscode)'},
        help_text="""HS code

HS code used for customs duties when shipped overseas. Must enter the correct number for international shipment 
clearance.

※ HScode : The Harmonized Commodity Description and Coding System, also known as the Harmonized System (HS) of 
tariff nomenclature is an internationally standardized system of names and numbers to classify traded products. 
It came into effect in 1988 and has since been developed and maintained by the World Customs Organization (WCO) 
(formerly the Customs Co-operation Council), an independent intergovernmental organization based in Brussels, 
Belgium, with over 200 member countries.""")
    product_weight = CustomFloatField(
        inp_field="product_weight", source="weight", allow_null=True, required=False,
        help_text="""Weight of product

Weight of whole product. Total weight including product, box, and packing weight is necessary for shipping.""")

    product_material = serializers.SerializerMethodField(help_text="""Material of product

The material of the item. You should enter each material and percentage of composing material if the product 
is has a multiple material.""")

    created_date = UnixTimestampField(
        source="reg_date", required=False, allow_null=True, read_only=True,
        help_text="""Created date

Date when product registered.""")
    updated_date = UnixTimestampField(
        source="edt_date", required=False, allow_null=True, read_only=True,
        help_text="""Updated date

Date when product modified.""")

    english_product_material = serializers.CharField(  # not implemented
        read_only=True, default=None)
    cloth_fabric = serializers.CharField(  # not implemented
        read_only=True, default=None)
    approve_status = serializers.CharField(  # not implemented
        read_only=True, default=None)

    sold_out = serializers.SerializerMethodField(help_text="""Whether sold out or stock is available

T: Out-of-stock
F: No out-of-stock""")

    use_naverpay = serializers.CharField(  # checking
        read_only=True, default=None)

    naverpay_type = serializers.CharField(  # not implemented
        read_only=True, default=None)

    use_kakaopay = CustomBooleanField(
        inpfname='use_kakaopay', allow_null=True, required=False, source='use_talkstore',
        help_text="""Whether to use Kakao Pay

T: Used
F: Not used""")

    retail_price = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    classification_code = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    shipping_area = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    additional_price = serializers.CharField(  # not implemented
        read_only=True, default=None)
    clearance_category_eng = serializers.CharField(  # not implemented
        read_only=True, default=None)
    clearance_category_kor = serializers.CharField(  # not implemented
        read_only=True, default=None)
    clearance_category_code = serializers.CharField(  # not implemented
        read_only=True, default=None)
    exposure_limit_type = serializers.CharField(  # not implemented
        read_only=True, default=None)
    exposure_group_list = serializers.CharField(  # not implemented
        read_only=True, default=None)
    set_product_type = serializers.CharField(  # not implemented
        read_only=True, default=None)

    shipping_fee_by_product = CustomBooleanField(
        inpfname='shipping_fee_by_product', source='dlv_alone', default='N', required=False,
        help_text="""Shipping fee by product

Set whether shipping fee will be charged separately or commonly.
If this set as FALSE, shipping fee will be charged commonly.

T: Used
F: Not used""")
    shipping_fee_type = serializers.SerializerMethodField(help_text="""Shipping charge

(When using 'Shipping charge individually') Type of shipping charge.""")

    main = serializers.CharField(  # not implemented
        read_only=True, default=None)
    market_sync = serializers.CharField(  # not implemented
        read_only=True, default=None)
    product_bundle = serializers.SerializerMethodField(help_text="""Product bundle

T: Use
F: Do not use""")

    product_tag = serializers.CharField(required=False, allow_null=True, source='keyword', help_text='Search keyword')

    # member_sale = CustomBooleanField(inpfname='member_sale', required=False, help_text="Member sale")

    # event_sale = CustomBooleanField(inpfname='event_sale', required=False, help_text="Event")
    #
    # dlv_alone = CustomBooleanField(inpfname='dlv_alone', required=False, help_text="Exclusive delivery")
    #
    # tax_free = CustomBooleanField(inpfname='tax_free', required=False, help_text="Tax-exempt product")

    icon = serializers.SerializerMethodField(help_text="Icons")

    list_icon = serializers.SerializerMethodField(help_text="List of icons")

    # icons = serializers.SerializerMethodField(help_text="Detail list of icons")

    # ref_prds = serializers.SerializerMethodField(help_text="Related product")

    # set_products = serializers.SerializerMethodField(help_text="Set product")

    category = serializers.SerializerMethodField(help_text="Search for items that displayed at a certain category.")

    description = serializers.CharField(required=False, allow_null=True, source='content2',
                                        help_text="Detail description of product. You may input description with HTML.")

    project_no = serializers.IntegerField(  # not implemented
        read_only=True, default=None)
    mobile_description = serializers.CharField(required=False, source='m_content')
    separated_mobile_description = CustomBooleanField(
        inpfname='separated_mobile_description', source='use_m_content', required=False, default='N',
        help_text="Whether to separate mobile description")

    payment_info = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    shipping_info = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    exchange_info = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    service_info = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    product_tax_type_text = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    country_hscode = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    simple_description = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    has_option = serializers.SerializerMethodField(help_text="Whether the product has options")

    option_type = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    shipping_calculation = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    shipping_method = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    prepaid_shipping_fee = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    shipping_period = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    shipping_scope = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    shipping_rates = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    origin_place_code = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    additional_information = serializers.SerializerMethodField(
        help_text="Additional information")

    image_upload_type = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    relational_product = serializers.SerializerMethodField(help_text="Relational product")
    select_one_by_option = serializers.CharField(read_only=True, default=None)
    translated_additional_description = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    translated_description = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    options = serializers.SerializerMethodField(help_text="Product options embed")
    variants = serializers.SerializerMethodField(help_text="Product variants embed")

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_display(self, obj):
        return 'F' if obj.stat == 4 else 'T'

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_sold_out(self, obj):
        return 'T' if obj.stat == 3 else 'F'

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_selling(self, obj):
        return 'T' if obj.stat == 2 else 'F'

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_tax_type(self, obj):
        return 'B' if obj.tax_free == 'Y' else 'A'

    @extend_schema_field({'type': 'string', 'example': None})
    def get_detail_image(self, obj):
        return 'https://example.com/media/' + obj.updir + "/" + obj.upfile2 if obj.updir and obj.upfile2 else None

    @extend_schema_field({'type': 'string', 'example': None})
    def get_list_image(self, obj):
        return 'https://example.com/media/' + obj.updir + "/" + obj.upfile3 if obj.updir and obj.upfile3 else None

    @extend_schema_field({'type': 'string', 'example': None})
    def get_additional_image(self, obj):
        return 'https://example.com/media/' + obj.updir + "/" + obj.upfile4 if obj.updir and obj.upfile4 else None

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_shipping_fee_type(self, obj):
        if obj.free_delivery == 'Y':
            return 'T'
        if obj.delivery_set == 1:
            return 'R'
        return None

    @extend_schema_field({'type': 'string', 'example': None})
    def get_product_material(self, obj):
        return self.context['product_filed_mapping'].get((obj.no, 2), None)

    @extend_schema_field({'type': 'string', 'example': None})
    def get_made_in_code(self, obj):
        return self.context['product_filed_mapping'].get((obj.no, 6), None)

    @extend_schema_field({'type': 'string', 'example': None})
    def get_made_date(self, obj):
        return self.context['product_filed_mapping'].get((obj.no, 8), None)

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_product_bundle(self, obj):
        return 'T' if obj.prd_type == 4 else 'F'

    @extend_schema_field(
        {'type': "string", 'format': 'binary',
         'example': {"soldout_icon": True, "recommend_icon": False, "new_icon": False}}
    )
    def get_list_icon(self, obj):
        icon_nos = [item for item in obj.icons.split('@') if item != '']
        icon_types = ProductIcon.objects.filter(no__in=icon_nos).values_list('itype', flat=True)

        return {
            "soldout_icon": "4" in icon_types,
            "recommend_icon": "1" in icon_types or "3" in icon_types or "5" in icon_types or "6" in icon_types,
            "new_icon": "2" in icon_types
        }

    @extend_schema_field(
        {'type': "string", 'format': 'binary', 'example': ["1", "2"]}
    )
    def get_icon(self, obj):
        return [item for item in obj.icons.split('@') if item != '']

    # @extend_schema_field({'type': 'string', 'format': 'binary', 'example': [
    #     {
    #         "no": 40,
    #         "upfile": "8c4c102fe94359b1da06b77da6f1e3e9.jpg",
    #         "reg_date": "2024/03/11 13:10",
    #         "preview": "https://example.com/media/_data/icon/8c4c102fe94359b1da06b77da6f1e3e9.jpg"
    #     },
    #     {
    #         "no": 41,
    #         "upfile": "cf21b9db67c0daca71b62f61c4f4be19.jpg",
    #         "reg_date": "2024/03/11 13:11",
    #         "preview": "https://example.com/media/_data/icon/cf21b9db67c0daca71b62f61c4f4be19.jpg"
    #     }
    # ]})
    # def get_icons(self, obj):
    #     icons_no = [item for item in obj.icons.split('@') if item != '']
    #     icons = ProductIcon.objects.only('no', 'upfile', 'reg_date').filter(no__in=icons_no).annotate(
    #         preview=Concat(Value('https://example.com/media/_data/icon/'),
    #                        F('upfile'), output_field=CharField()),
    #     ).values(
    #         'no', 'upfile', 'reg_date', 'preview').order_by('sort')
    #     seoul_tz = pytz.timezone('Asia/Seoul')
    #
    #     for icon in icons:
    #         icon['reg_date'] = timezone.datetime.fromtimestamp(
    #             icon['reg_date'], tz=seoul_tz).strftime("%Y/%m/%d %H:%M")
    #
    #     return icons

    # @extend_schema_field({'type': 'string', 'format': 'binary', 'example': []})
    # def get_ref_prds(self, obj):
    #     ref_prds = ProductRefprd.objects.filter(pno=obj.no).values('group', 'ref_pno', 'sort', 'reg_date')
    #     return ref_prds

    # @extend_schema_field({'type': 'string', 'format': 'binary', 'example': []})
    # def get_set_products(self, obj):
    #     set_prds = ProductRefprd.objects.filter(
    #         pno=obj.no, group='99').values('no', 'group', 'refpno').order_by('sort')
    #     ref_prds_numbers = [item['refpno'] for item in set_prds]
    #
    #     ref_prds_qs = Product.objects.only('no', 'name', 'sell_prc', 'updir', 'upfile3', 'set_each').filter(
    #         no__in=ref_prds_numbers).annotate(
    #         product_name=F('name'),
    #         sell_price=F('sell_prc'),
    #         no_single=Case(
    #             When(set_each='Y', then=Value('T')),
    #             When(set_each='N', then=Value('F')),
    #             default=Value('F'),  # Default to 'F' if the value is not 'Y' or 'N'
    #             output_field=CharField()
    #         ),
    #         thumb=Concat(Value('https://example.com/media/'), 'updir', Value('/'), 'upfile3',
    #                      output_field=CharField()),
    #
    #     ).values('no', 'product_name', 'sell_price', 'no_single', 'thumb')
    #
    #     ref_prds_info = {item['no']: item for item in ref_prds_qs}
    #
    #     for set_prd in set_prds:
    #         refpno = set_prd.pop('refpno', None)
    #         if refpno in ref_prds_info:
    #             set_prd.update(ref_prds_info[refpno])
    #     return set_prds

    @extend_schema_field({'type': 'string', 'format': 'binary', 'example': []})
    def get_category(self, obj):
        response_category = []
        categories = ProductLink.objects.filter(pno=obj.no).values('ctype', 'nbig', 'nmid', 'nsmall', 'ndepth4')
        for category in categories:
            if category['ndepth4'] != 0:
                category_no = category['ndepth4']
            elif category['nsmall'] != 0:
                category_no = category['nsmall']

            elif category['nmid'] != 0:
                category_no = category['nmid']
            else:
                category_no = category['nbig']

            response_category.append({
                "category_no": category_no,
                "recommend": "T" if category['ctype'] == "1" else "F",
                "new": "T" if category['ctype'] == "2" else "F"})
        return response_category

    # @extend_schema_field({'type': 'string', 'format': 'binary'})
    # def get_category(self, obj):
    #     categories = ProductLink.objects.filter(pno=obj.no).values(
    #         'idx', 'ctype', 'nbig', 'nmid', 'nsmall', 'ndepth4')
    #
    #     response_category = []
    #
    #     category_numbers = {cat[key] for cat in categories
    #                         for key in ['nbig', 'nmid', 'nsmall', 'ndepth4'] if cat[key] != 0}
    #     category_mapping = Category.objects.only('no', 'name').filter(no__in=category_numbers).values('no', 'name')
    #     category_mapping = {str(cat['no']): cat['name'] for cat in category_mapping}
    #     for category in categories:
    #         category = {
    #             "idx": str(category['idx']),
    #             "ctype": category['ctype'],
    #             "big": str(category['nbig']),
    #             "mid": str(category['nmid']),
    #             "small": str(category['nsmall']),
    #             "depth4": str(category['ndepth4']),
    #
    #         }
    #         category.update({
    #             "0": category_mapping.get(category['big'], None),
    #             "1": category_mapping.get(category['mid'], None),
    #             "2": category_mapping.get(category['small'], None),
    #             "3": category_mapping.get(category['depth4'], None),
    #             "tree": ' > '.join(category_mapping[no] for no in
    #                                [category["big"], category["mid"], category["small"], category["depth4"]] if
    #                                no in category_mapping)
    #         })
    #         response_category.append(category)
    #
    #     return response_category

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_has_option(self, obj):
        return 'T' if ProductOptionSet.objects.filter(pno=obj.no).exists() else 'F'

    @extend_schema_field({'type': 'string', 'format': 'binary', 'example': []})
    def get_relational_product(self, obj):
        ref_prds = ProductRefprd.objects.filter(pno=obj.no, group=1).values_list('refpno', flat=True)
        relational_product = []
        for prd in ref_prds:
            if ProductRefprd.objects.filter(pno=prd, refpno=obj.no, group=1).exists():
                relational_product.append({
                    "product_no": prd,
                    "interrelated": "T"
                })
            else:
                relational_product.append({
                    "product_no": prd,
                    "interrelated": "F"
                })
        return relational_product

    @extend_schema_field({'type': 'string', 'format': 'binary', 'example': []})
    def get_additional_information(self, obj):
        config = WmConfig.objects.filter(name__in=('prd_etc1', 'prd_etc2', 'prd_etc3')).values('name', 'value')

        i = 1
        for item in config:
            item['key'] = item.pop('name')
            item['name'] = 'additional_information_' + str(i)
            i += 1
        return config

    @extend_schema_field({'type': "string", 'format': 'binary',
                          'example': {
                              "common1": {"value": "", "is_default": "T"},
                              "common2": {"value": "", "is_default": "T"},
                              "common3": {"value": "", "is_default": "T"},
                          }
                          })
    def get_commoninfo(self, obj):
        common_info = {}
        for i, content in enumerate([obj.content3, obj.content4, obj.content5], start=1):
            value = "" if content == 'default' else content
            is_default = "T" if content == 'default' else "F"
            common_info[f"common{i}"] = {"value": value, "is_default": is_default}
        return common_info

    @extend_schema_field({'type': 'string', 'example': None})
    def get_options(self, obj):
        queryset = ProductOptionItem.objects.filter(pno=obj.no)
        chip_idx = queryset.values_list('chip_idx', flat=True).distinct()

        option_set = ProductOptionSet.objects.filter(pno=obj.no).values()
        option_set_mapping = {}
        additional_option_set_mapping = {}

        opt_color_chip = ProductOptionColorchip.objects.filter(no__in=chip_idx).values(
            'no', 'code', "name", "updir", "upfile1")
        opt_color_chip_mapping = {chip['no']: chip for chip in opt_color_chip}

        for opt in option_set:
            if opt['otype'] not in ('4A', '4B'):
                option_set_mapping[(opt['no'])] = opt
            else:
                additional_option_set_mapping[(opt['no'])] = opt

        serializer = ProductOptionSerializer(
            queryset,
            context={
                'product_no': obj.no,
                'option_set_mapping': option_set_mapping,
                'opt_color_chip_mapping': opt_color_chip_mapping,
                'additional_option_set_mapping': additional_option_set_mapping
            })

        return serializer.data

    @extend_schema_field({'type': 'string', 'example': None})
    def get_variants(self, obj):
        option_items = ProductOptionItem.objects.filter(pno=obj.no).values('no', 'opno', 'iname', 'add_price')

        option_sets = ProductOptionSet.objects.filter(
            pno=obj.no).values('no', 'name')

        option_set_mapping = {option['no']: option['name'] for option in option_sets}
        options = []
        for item in option_items:
            options.append({
                'no': item['no'],
                'name': option_set_mapping[item['opno']],
                'value': item['iname'],
                'add_price': item['add_price'],
            })

        options_mapping = {option.pop('no'): option for option in options}

        if obj.ea_type == "1":

            queryset = ErpComplexOption.objects.filter(pno=obj.no)

            serializer = ProductVariantSerializer(
                queryset, many=True,
                context={
                    'options_mapping': options_mapping,
                    'product_stat_mapping': obj.stat
                })
        else:

            option_items_lists = [ProductOptionItem.objects.filter(opno=option_set['no']).order_by('no')
                                  for option_set in option_sets]

            if len(option_items_lists) > 1:
                combinations = list(product(*option_items_lists))
            else:
                combinations = [(item,) for item_list in option_items_lists for item in item_list]

            variants = []
            for combo in combinations:
                variant_code_parts = [obj.no] + [item.no for item in combo]
                variant_code = '-'.join(map(str, variant_code_parts))
                additional_amount = sum([item.add_price for item in combo])

                variants.append({
                    'variant_code': variant_code,
                    'options': [options_mapping[item.no] for item in combo],
                    'additional_amount': additional_amount
                })

            if not combinations:
                variants.append({
                    'variant_code': f"{obj.no}",
                    'options': None,
                })
            serializer = ProductVariantCustomSerializer(
                data=variants, many=True,
                context={'product_no': obj.no})
            serializer.is_valid()
        return serializer.data

    def __init__(self, *args, **kwargs):
        fields = kwargs.pop("fields", [])
        embed = kwargs.pop("embed", [])

        if fields:
            for item in dict(self.fields):
                if item not in fields and item in products_resource_field:
                    self.fields.pop(item)

        for item in dict(self.fields):
            if item not in embed and item in products_embed_fields:
                self.fields.pop(item)

        super().__init__(*args, **kwargs)

    class Meta:
        model = Product
        fields = [
            "shop_no", "product_no", "product_code", "custom_product_code", "internal_product_name",
            "product_name", "eng_product_name", "supply_product_name", "model_name", "price_excluding_tax",
            "price", "supply_price", "display", "selling", "product_condition", "product_used_month",
            "summary_description", "margin_rate", "tax_calculation", "tax_type", "tax_rate", "price_content",
            "buy_limit_by_product", "buy_limit_type", "buy_group_list", "buy_member_id_list", "use_naverpay",
            "repurchase_restriction", "single_purchase_restriction", "buy_unit_type", "buy_unit",
            "order_quantity_limit_type", "minimum_quantity", "maximum_quantity", "points_by_product",
            "points_setting_by_payment", "points_amount", "except_member_points", "product_volume",
            "adult_certification", "detail_image", "list_image", "tiny_image", "small_image", "additional_image",
            "manufacturer_code", "trend_code", "brand_code", "supplier_code", "made_date", "release_date",
            "expiration_date", "origin_classification", "origin_place_no", "origin_place_value", "made_in_code",
            "icon_show_period", "hscode", "product_weight", "product_material", "created_date", "updated_date",
            "english_product_material", "cloth_fabric", "approve_status", "sold_out", "use_naverpay",
            "naverpay_type", "use_kakaopay", "retail_price", "classification_code", "shipping_area",
            "additional_price", "clearance_category_eng", "clearance_category_kor", "clearance_category_code",
            "exposure_limit_type", "exposure_group_list", "set_product_type", "shipping_fee_by_product",
            "shipping_fee_type", "main", "market_sync", "product_bundle",
            "product_tag", "icon", "list_icon", "variants", "options",
            "category", "description", "project_no", "mobile_description",
            "separated_mobile_description", "payment_info", "shipping_info", "exchange_info", "service_info",
            "product_tax_type_text", "country_hscode", "simple_description", "has_option", "option_type",
            "shipping_calculation", "shipping_method", "prepaid_shipping_fee", "shipping_period", "shipping_scope",
            "shipping_rates", "origin_place_code", "additional_information", "image_upload_type",
            "relational_product", "select_one_by_option", "translated_additional_description", "translated_description",
        ]


class ProductAddCategorySerializer(BaseSerializer):
    category_no = serializers.IntegerField(required=True, help_text="Category no")
    recommend = CustomBooleanField(inpfname='recommend', required=False, default='N', help_text="Recommend")
    new = CustomBooleanField(inpfname='new', required=False, default='N', help_text="New")

    def validate(self, data):
        recommend = data.get('recommend', 'N')
        new = data.get('new', 'N')
        # assume that recommend -> ctype=1 and new -> ctype=2

        if recommend == 'Y' and new == 'Y':
            raise serializers.ValidationError(
                {'recommend': '[recommend] and [new] cannot be `T` at the same time. '
                              '(parameter.recommend, parameter.new)'})
        return data

    @staticmethod
    def validate_category_no(category_no):
        try:
            category_instance = Category.objects.only('no', 'level', 'no', 'big', 'mid', 'small').get(no=category_no)
            product_link_data = {
                'sort_big': 0,
                'sort_mid': 0,
                'sort_small': 0,
                'sort_depth4': 0,
            }

            if category_instance.level == "1":
                product_link_data.update(
                    {"nbig": category_instance.no, "nmid": 0, "nsmall": 0, "ndepth4": 0})
            elif category_instance.level == "2":
                product_link_data.update(
                    {"nbig": category_instance.big, "nmid": category_instance.no, "nsmall": 0, "ndepth4": 0})
            elif category_instance.level == "3":
                product_link_data.update(
                    {"nbig": category_instance.big, "nmid": category_instance.mid,
                     "nsmall": category_instance.no, "ndepth4": 0})
            elif category_instance.level == "4":
                product_link_data.update(
                    {"nbig": category_instance.big, "nmid": category_instance.mid,
                     "nsmall": category_instance.small, "ndepth4": category_instance.no})
            else:
                # category level can not have value other than 1, 2, 3, 4
                pass

        except Exception as ex:
            print("Error category not found:", ex)
            raise serializers.ValidationError('[category_no] is not found. (parameter.category_no)')
        return product_link_data


class RelationalProductSerializer(BaseSerializer):
    product_no = serializers.IntegerField(required=True, help_text="Product no")
    interrelated = CustomBooleanField(inpfname='interrelated', required=False, default='N', help_text="Interrelated")

    @staticmethod
    def validate_product_no(product_no):
        if not Product.objects.filter(no=product_no).exists():
            raise serializers.ValidationError('[product_no] is not found. (parameter.product_no)')

        return product_no


class ProductOptionsCreateSerializer(BaseSerializer):
    name = serializers.CharField(required=True, help_text="Option name")
    value = CustomListSerializer(
        inp_field='value', child=CustomCharField(inp_field='value'), required=True, help_text="Option value")


class ProductCreateUpdateSerializer(ProductResourceSerializer):
    category = None
    detail_image = serializers.CharField(
        required=False, help_text="Detail image", max_length=60,
        error_messages={'max_length': '[detail_image] cannot have more than 60 characters. (parameter.detail_image)'},)

    list_image = serializers.CharField(
        required=False, max_length=60,
        error_messages={'max_length': '[list_image] cannot have more than 60 characters. (parameter.list_image)'},
        help_text="List image")
    additional_image = serializers.CharField(
        required=False, help_text="Additional image", max_length=60,
        error_messages={'max_length': '[additional_image] cannot have more than 60 characters. '
                                      '(parameter.additional_image)'},)

    add_category_no = ProductAddCategorySerializer(
        required=False, allow_null=True, many=True, help_text="Category no to add")

    relational_product = RelationalProductSerializer(
        required=False, allow_null=True, many=True, help_text="Relational product")

    product_material = serializers.CharField(required=False, help_text="Product material")
    made_in_code = serializers.CharField(required=False, help_text="Made in code")
    made_date = serializers.CharField(required=False, help_text="Made date")

    sold_out = CustomBooleanField(inpfname='sold_out', default='N', required=False, help_text="Whether sold out")
    display = CustomBooleanField(inpfname='display', default='N', required=False, help_text="Whether display")
    selling = CustomBooleanField(inpfname='selling', default='N', required=False, help_text="Whether selling")
    shipping_fee_type = serializers.CharField(  # checking ...
        required=False, help_text="Shipping fee type")
    # icon = serializers.ListSerializer(help_text="List image")
    additional_information = serializers.CharField(
        # update later now get specific keys (prd_etc1 prd_etc2 prd_etc3) so that cannot update

        required=False, help_text="Additional information")

    has_option = CustomBooleanField(
        inpfname='has_option', default='N', required=False, help_text="Whether the product has options")

    options = ProductOptionsCreateSerializer(many=True, required=False, help_text="Product options")

    def __init__(self, *args, **kwargs):
        super(BaseModelSerializer, self).__init__(*args, **kwargs)

        if self.instance is not None:
            self.fields.pop('has_option', None)
            self.fields.pop('options', None)

    # @staticmethod
    # --- checking ...
    # def validate_shipping_fee_type(shipping_fee_type):
    #     if shipping_fee_type not in ('T', 'M', 'D', 'N', 'C', 'R'):
    #         raise serializers.ValidationError(
    #             '[shipping_fee_type] is invalid. (parameter.shipping_fee_type)')

    @staticmethod
    def validate_minimum_quantity(minimum_quantity):
        try:
            minimum_quantity = int(minimum_quantity)
            if minimum_quantity < 1:
                raise serializers.ValidationError('[minimum_quantity] is invalid. (parameter.minimum_quantity)')
            return minimum_quantity
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[minimum_quantity] is invalid. (parameter.minimum_quantity)')

    @staticmethod
    def validate_maximum_quantity(maximum_quantity):
        try:
            maximum_quantity = int(maximum_quantity)
            if maximum_quantity < 0:
                raise serializers.ValidationError('[maximum_quantity] is invalid. (parameter.maximum_quantity)')
            return maximum_quantity
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[maximum_quantity] is invalid. (parameter.maximum_quantity)')

    # @staticmethod
    # def validate_maximum_quantity_member(maximum_quantity_member):
    #     if maximum_quantity_member and maximum_quantity_member < 0:
    #         raise serializers.ValidationError(
    #             '[maximum_quantity_member] is invalid. (parameter.maximum_quantity_member)')
    #     return maximum_quantity_member

    @staticmethod
    def validate_product_weight(product_weight):
        if product_weight and product_weight < 0:
            raise serializers.ValidationError('[product_weight] is invalid. (parameter.product_weight)')
        return product_weight

    @staticmethod
    def validate_options(options):
        if not options:
            return options  # Skip validation if options are not provided

        names_seen = set()
        for option in options:
            # Validate unique names
            if option['name'] in names_seen:
                raise serializers.ValidationError(
                    f"Duplicate options name found: {option['name']}. (parameter.options)")
            names_seen.add(option['name'])

            # Validate unique values within each option
            values_seen = set()
            for item_value in option['value']:
                if item_value in values_seen:
                    raise serializers.ValidationError(
                        f"Duplicate options value found in {option['name']}: {item_value} (parameter.options)")
                values_seen.add(item_value)

        return options

    def validate(self, data):
        if ('min_ord' in data and data['min_ord'] and 'max_ord' in data and data['max_ord']
                and data['min_ord'] > data['max_ord']):
            raise serializers.ValidationError(
                {'minimum_quantity': '[minimum_quantity] cannot be greater than maximum quantity. '
                                     '(parameter.minimum_quantity)'})

        display = data.get('display', '')
        selling = data.get('selling', '')
        sold_out = data.get('sold_out', '')

        if selling == 'Y' and sold_out == 'Y':
            raise serializers.ValidationError(
                {'selling': '[selling] and [sold_out] cannot be `T` at the same time. '
                            '(parameter.selling, parameter.sold_out)'})
        if display == 'Y' and selling == 'N' and sold_out == 'N':
            raise serializers.ValidationError(
                {'display': "When display is `T`, selling or sold_out must be `T`. "
                            "(parameter.display, parameter.selling, parameter.sold_out)"})

        if selling == 'Y' and display == 'N':
            raise serializers.ValidationError(
                {'selling': "When selling is `T`, display must be `T`. "
                            "(parameter.selling, parameter.display)"}
            )

        if sold_out == 'Y' and display == 'N':
            raise serializers.ValidationError(
                {'sold_out': "When sold_out is `T`, display must be `T`. "
                             "(parameter.sold_out, parameter.display)"}
            )

        if display == 'N':
            data['stat'] = 4
        else:
            if selling == 'Y':
                data['stat'] = 2
            elif sold_out == 'Y':
                data['stat'] = 3

        if self.instance is None:
            has_option = data.get('has_option', 'N')
            options = data.get('options', [])

            if has_option == 'Y':
                if not options:
                    raise serializers.ValidationError(
                        {"options": "[options] is required when has_option is `T`. (parameter.options)"})
            else:
                if options:
                    raise serializers.ValidationError(
                        {"options": "[Options] The function cannot be used without [has_option]. (parameter.options)"})

        return data

    @staticmethod
    def validate_detail_image(detail_image):
        try:
            updir, upfile2 = detail_image.rsplit("/", 1)
            return updir, upfile2
        except Exception as ex:
            print(ex)
            return '', ''

    @staticmethod
    def validate_list_image(list_image):
        try:
            updir, upfile4 = list_image.rsplit("/", 1)
            return updir, upfile4

        except Exception as ex:
            print(ex)
            return '', ''

    @staticmethod
    def validate_additional_image(list_image):
        try:
            updir, upfile3 = list_image.rsplit("/", 1)
            return updir, upfile3

        except Exception as ex:
            print(ex)
            return '', ''

    @staticmethod
    def validate_relational_product(relational_product):
        product_nos = [product.get('product_no') for product in relational_product]
        if len(product_nos) != len(set(product_nos)):
            raise serializers.ValidationError("[relational_product.product_no] must be unique in the request."
                                              " (parameter.relational_product.product_no)")
        return relational_product

    def create(self, validated_data):
        updir2, upfile2 = validated_data.get('detail_image', ('', ''))
        updir3, upfile3 = validated_data.get('list_image', ('', ''))
        updir4, upfile4 = validated_data.get('additional_image', ('', ''))

        if updir2:
            updir = updir2
        elif updir3:
            updir = updir3
        elif updir4:
            updir = updir4
        else:
            updir = ''
        product_instance = Product.objects.create(
            hash=generate_product_hash(),
            code=generate_product_code(),
            name_referer=validated_data.get('name_referer', ''),
            keyword=validated_data.get('keyword', ''),
            name=validated_data.get('name', ''),
            icons=validated_data.get('icons', ''),
            free_delivery=validated_data.get('free_delivery', 'N'),
            use_talkpay='N',
            use_talkstore=validated_data.get('use_talkstore', 'N'),
            sell_prc_consultation=validated_data.get('sell_prc_consultation'),

            sell_prc=validated_data.get('sell_prc', 0.0),
            normal_prc=validated_data.get('normal_prc', 0.0),
            content1=validated_data.get('content1', ''),
            content2=validated_data.get('content2', ''),
            content3=validated_data.get('common1', ''),
            content4=validated_data.get('common2', ''),
            content5=validated_data.get('common3', ''),
            min_ord=validated_data.get('min_ord', '1'),
            max_ord=validated_data.get('max_ord', '0'),
            # max_ord_mem=validated_data.get('max_ord_mem', 0),
            updir=updir,
            upfile1='',
            upfile2=upfile2,
            upfile3=upfile3,
            upfile4=upfile4,
            hs_code=validated_data.get('hs_code', ''),
            weight=validated_data.get('weight', 0.0),
            ori_no=validated_data.get('ori_no', 0),
            reg_date=timezone.datetime.now().timestamp(),
            edt_date=timezone.datetime.now().timestamp(),

            prd_type=validated_data.get('prd_type', '1'),
            origin_name=validated_data.get('origin_name', ''),
            origin_prc=validated_data.get('origin_prc', 0.0),
            stat=validated_data.get('stat', 4),

            m_content=validated_data.get('m_content', ''),
            use_m_content=validated_data.get('use_m_content', 'N'),

            event_sale=validated_data.get('event_sale', 'N'),
            dlv_alone=validated_data.get('dlv_alone', 'N'),
            tax_free=validated_data.get('tax_free', 'N'),

            perm_lst=validated_data.get('perm_lst', 'N'),
            perm_dtl=validated_data.get('perm_dtl', 'N'),
            perm_sch=validated_data.get('perm_sch', 'N'),

            # -------------------------------    dummy data    ---------------------------------------------------------

            member_sale='N',
            nstoreid=0,
            seller="",
            max_ord_mem=0,
            stock_yn='N',
            checkout='N',
            seller_idx=0,
            sell_prc9=0.0,
            set_rate='',
            m_sell_prc=0.0,
            m_normal_prc=0.0,
            milage=0.0,
            set_sale_prc=0.0,
            set_sale_type="m",
            set_each="N",
            ea_type=1,  # generate barcode
            ea=0,
            qty_rate='',
            w4=0,
            w5=0,
            h4=0,
            h5=0,
            smartstore='N',
            storage_no=0,
            fieldset=0,
            rev_cnt=0,
            rev_avg=0,
            rev_total=0,
            top_prd='',
            qna_cnt=0,
            hit_view=0,
            hit_order=0,
            hit_sales=0,
            hit_search=0,
            hit_cart=0,
            hit_wish=0,
            etc1=0,
            etc2=0,
            show_mobile='Y',
            oversea_free_delivery='N',
            no_ep='N',
            no_milage='N',
            no_cpn='N',
            gift_use='Y',
            wm_sc=0,
            sortbig=0,
            sortmid=0,
            sortsmall=0,
            sortdepth4=0,
            edt_date2=0,
            del_stat=0,
            del_date=0,
            del_admin=0,
            ts_use='N',
            ts_set=0,
            ts_dates=0,
            ts_datee=0,
            ts_names='',
            ts_namee='',
            ts_event_type='1',
            ts_saleprc=0,
            ts_saletype='0',
            ts_cut=1,
            ts_state=0,
            ts_ing='N',
            delivery_set=0,
            partner_no=0,
            partner_stat='0',
            partner_rate=0.0,
            dlv_type='',
            n_store_check='N',
            compare_today_start='N',
            import_flag='N',
            sell_prc_consultation_msg=None,

            # -----------------------------    end dummy data    -------------------------------------------------------

        )

        add_category_no = validated_data.get('add_category_no', None)

        if add_category_no:
            for category in add_category_no:
                if category['new'] == "Y":
                    category['category_no'].update({'ctype': "2"})
                elif category['recommend'] == "Y":
                    category['category_no'].update({'ctype': "1"})
                else:
                    category['category_no'].update({'ctype': "3"})

                ProductLink.objects.create(pno=product_instance.no, **category['category_no'])

        relational_product = validated_data.get('relational_product', None)

        if relational_product:
            for refproduct in relational_product:
                interrelated = refproduct.get('interrelated', 'N')
                ProductRefprd.objects.get_or_create(
                    pno=product_instance.no,
                    refpno=refproduct['product_no'],
                    group=1,
                    defaults={'sort': 0, 'reg_date': timezone.now().timestamp(), 'ori_no': 0}
                )
                if interrelated == 'Y':
                    ProductRefprd.objects.get_or_create(
                        pno=refproduct['product_no'],
                        refpno=product_instance.no,
                        group=1,
                        defaults={'sort': 0, 'reg_date': timezone.now().timestamp(), 'ori_no': 0},
                    )
        has_option = validated_data.get('has_option', 'N')
        if has_option == 'Y':
            options_sets_items = [[] for _ in range(len(validated_data.get('options')))]
            for option_idx, option in enumerate(validated_data.get('options')):
                option_name = option['name']
                option_values = option['value']
                option_instance = ProductOptionSet.objects.create(
                    name=option_name,
                    necessary='Y',
                    otype='2A',
                    how_cal='1',
                    deco_use='N',
                    deco1=None,
                    deco2=None,
                    unit='',
                    items=None,
                    pno=product_instance.no,
                    stat='2',
                    reg_date=timezone.now().timestamp(),
                    sort=0,
                    ea_ck='N',
                    items_ea=None,
                    out_hide='N',
                    updir='',
                    upfile1='',
                    desc='',
                    partner_no=0,
                    ori_no=0
                )
                for value in option_values:
                    option_item_no = ProductOptionItem.objects.create(
                        pno=product_instance.no,
                        opno=option_instance.no,
                        iname=value,
                        add_price=0,
                        ea=0,
                        max_val=0,
                        min_val=0,
                        add_price_option=0,
                        min_area=0,
                        min_area_option="N",
                        sort=0,
                        reg_date=timezone.now().timestamp(),
                        hidden="N",
                        ds_opt=None,
                        chip_idx=0,
                        complex_no=0,
                        ori_no=0,
                    ).no
                    options_sets_items[option_idx].append(option_item_no)
            combinations = product(*options_sets_items)
            formatted_combinations = ['_' + '_'.join(str(option) for option in combo) + '_' for combo in combinations]
            variants = [
                ErpComplexOption(
                    barcode=generate_barcode(),
                    sku='',
                    pno=product_instance.no,
                    qty=0,
                    complex_option_name='',
                    opt1=0,
                    opt2=0,
                    auto_create_yn='N',
                    base_stock_qty=0,
                    safe_stock_qty=0,
                    force_soldout='N',
                    limit_qty=0,
                    del_yn='N',
                    reg_user='admin',
                    reg_date=timezone.now(),
                    upd_user=None,
                    upd_date=None,
                    remote_ip=self.context.get('remote_ip', ''),
                    opts=opts,
                    is_soldout='N',
                    color_cd='',
                    size_cd='',
                    ori_no=0,
                ) for opts in formatted_combinations
            ]
            ErpComplexOption.objects.bulk_create(variants)

        else:
            ErpComplexOption.objects.create(
                barcode=generate_barcode(),
                sku='',
                pno=product_instance.no,
                qty=0,
                complex_option_name='',
                opt1=0,
                opt2=0,
                auto_create_yn='N',
                base_stock_qty=0,
                safe_stock_qty=0,
                force_soldout='N',
                limit_qty=0,
                del_yn='N',
                reg_user='admin',
                reg_date=timezone.now(),
                upd_user=None,
                upd_date=None,
                remote_ip=self.context.get('remote_ip', ''),
                opts='',
                is_soldout='N',
                color_cd='',
                size_cd='',
                ori_no=0,
            )

        if 'made_in_code' in validated_data:
            ProductFiled.objects.update_or_create(
                pno=product_instance.no, value=validated_data['made_in_code'], fno=6,
                defaults={'ori_no': 0})

        if 'product_material' in validated_data:
            ProductFiled.objects.update_or_create(
                pno=product_instance.no, value=validated_data['product_material'], fno=2,
                defaults={'ori_no': 0})

        if 'made_date' in validated_data:
            ProductFiled.objects.update_or_create(
                pno=product_instance.no, value=validated_data['made_date'], fno=8,
                defaults={'ori_no': 0})

        return product_instance

    def update(self, instance, validated_data):
        instance.name = validated_data.get('name', instance.name)
        instance.code = validated_data.get('code', instance.code)
        instance.name_referer = validated_data.get('name_referer', instance.name_referer)
        instance.keyword = validated_data.get('keyword', instance.keyword)
        instance.prd_type = validated_data.get('prd_type', instance.prd_type)
        instance.origin_name = validated_data.get('origin_name', instance.origin_name)
        instance.origin_prc = validated_data.get('origin_prc', instance.origin_prc)
        instance.stat = validated_data.get('stat', instance.stat)
        instance.sell_prc = validated_data.get('sell_prc', instance.sell_prc)
        instance.normal_prc = validated_data.get('normal_prc', instance.normal_prc)
        instance.icons = validated_data.get('icons', instance.icons)
        instance.content1 = validated_data.get('content1', instance.content1)
        instance.content2 = validated_data.get('content2', instance.content2)
        instance.content3 = validated_data.get('common1', instance.content3)
        instance.content4 = validated_data.get('common2', instance.content4)
        instance.content5 = validated_data.get('common3', instance.content5)
        # instance.ea_type = validated_data.get('ea_type', instance.ea_type)
        instance.min_ord = validated_data.get('min_ord', instance.min_ord)
        instance.max_ord = validated_data.get('max_ord', instance.max_ord)
        instance.max_ord_mem = validated_data.get('max_ord_mem', instance.max_ord_mem)

        updir2, upfile2 = validated_data.get('detail_image', ('', ''))
        updir3, upfile3 = validated_data.get('list_image', ('', ''))
        updir4, upfile4 = validated_data.get('additional_image', ('', ''))

        if updir2:
            updir = updir2
        elif updir3:
            updir = updir3
        elif updir4:
            updir = updir4
        else:
            updir = ''

        instance.updir = updir if updir else instance.updir
        # instance.upfile1 = validated_data.get('upfile1', instance.upfile1)
        instance.upfile2 = upfile2 if upfile2 else instance.upfile2
        instance.upfile3 = upfile3 if upfile3 else instance.upfile3
        instance.upfile4 = upfile4 if upfile4 else instance.upfile4
        instance.hs_code = validated_data.get('hs_code', instance.hs_code)
        instance.weight = validated_data.get('weight', instance.weight)
        instance.edt_date = timezone.datetime.now().timestamp()
        instance.use_talkstore = validated_data.get('use_talkstore', instance.use_talkstore)

        instance.m_content = validated_data.get('m_content', instance.m_content)
        instance.use_m_content = validated_data.get('use_m_content', instance.use_m_content)

        instance.event_sale = validated_data.get('event_sale', instance.event_sale)
        instance.dlv_alone = validated_data.get('dlv_alone', instance.dlv_alone)
        instance.tax_free = validated_data.get('tax_free', instance.tax_free)

        instance.perm_lst = validated_data.get('perm_lst', instance.perm_lst)
        instance.perm_dtl = validated_data.get('perm_dtl', instance.perm_dtl)
        instance.perm_sch = validated_data.get('perm_sch', instance.perm_sch)

        instance.save()

        add_category_no = validated_data.get('add_category_no', None)
        if add_category_no:
            for category in add_category_no:
                new = category.get('new', 'N')
                recommend = category.get('recommend', 'N')
                if new == "Y":
                    category['category_no'].update({'ctype': "2"})
                elif recommend == "Y":
                    category['category_no'].update({'ctype': "1"})
                else:
                    category['category_no'].update({'ctype': "3"})
                cat = category['category_no']
                ProductLink.objects.update_or_create(
                    pno=instance.no, nbig=cat['nbig'], nmid=cat['nmid'], nsmall=cat['nsmall'], ndepth4=cat['ndepth4'],
                    defaults={
                        'ctype': cat['ctype'], 'sort_big': cat['sort_big'], 'sort_mid': cat['sort_mid'],
                        'sort_small': cat['sort_small'], 'sort_depth4': cat['sort_depth4'],
                    })

        relational_product = validated_data.get('relational_product', None)

        if relational_product:
            for refproduct in relational_product:
                interrelated = refproduct.get('interrelated', 'N')

                ProductRefprd.objects.get_or_create(
                    pno=instance.no,
                    refpno=refproduct['product_no'],
                    group=1,
                    defaults={
                        'sort': 0,
                        'reg_date': timezone.now().timestamp(),
                        'ori_no': 0,
                    }
                )
                if interrelated == 'Y':
                    ProductRefprd.objects.get_or_create(
                        pno=refproduct['product_no'],
                        refpno=instance.no,
                        group=1,
                        defaults={
                            'sort': 0,
                            'reg_date': timezone.now().timestamp(),
                            'ori_no': 0,
                        }
                    )
                else:
                    ProductRefprd.objects.filter(
                        pno=refproduct['product_no'], refpno=instance.no, group=1).delete()

        if 'made_in_code' in validated_data:
            ProductFiled.objects.update_or_create(
                pno=instance.no, value=validated_data['made_in_code'], fno=6,
                defaults={'ori_no': 0})

        if 'product_material' in validated_data:
            ProductFiled.objects.update_or_create(
                pno=instance.no, value=validated_data['product_material'], fno=2,
                defaults={'ori_no': 0})

        if 'made_date' in validated_data:
            ProductFiled.objects.update_or_create(
                pno=instance.no, value=validated_data['made_date'], fno=8,
                defaults={'ori_no': 0})

        return instance

    class Meta(ProductSerializer.Meta):
        fields = (ProductSerializer.Meta.fields +
                  ["product_tag", "icon", "list_icon", "add_category_no", "description", "project_no",
                   "mobile_description", "separated_mobile_description", "payment_info", "shipping_info",
                   "exchange_info", "service_info", "product_tax_type_text", "country_hscode", "simple_description",
                   "has_option", "option_type", "shipping_calculation", "shipping_method", "prepaid_shipping_fee",
                   "shipping_period", "shipping_scope", "shipping_rates", "origin_place_code",
                   "additional_information", "image_upload_type", "relational_product", "select_one_by_option",
                   "translated_additional_description", "translated_description", 'has_option', 'options'])


class CountProductSerializer(BaseSerializer):
    count = serializers.IntegerField(help_text="Count of products")


class DeleteProductSerializer(BaseSerializer):
    product_no = serializers.IntegerField(help_text="Deleted product number")


class ListProductsQueryParamsSerializer(BaseSerializer):
    since_product_no = serializers.IntegerField(default=None, required=False,
                                                help_text='Search after a certain product number.')
    custom_product_code = serializers.CharField(
        required=False, help_text='Search products with custom_product_code parameter')
    product_no = serializers.CharField(required=False, help_text="Retrieve multiple product")
    fields = serializers.CharField(required=False, help_text='Use the "fields" parameter to view specific details')
    embed = serializers.CharField(required=False, help_text='Use the "embed" parameter to view specific details')
    limit = serializers.IntegerField(default=10, required=False, help_text='Limit the number of results')
    offset = serializers.IntegerField(default=0, required=False, help_text='Skip the number of results')

    @staticmethod
    def validate_limit(limit):
        if limit < 1:
            raise serializers.ValidationError('[limit] must be greater than or equal 0. (parameter.limit)')
        if limit > 100:
            raise serializers.ValidationError('[limit] must be less than or equal 100. (parameter.limit)')

        return limit

    @staticmethod
    def validate_offset(offset):
        if offset > 5_000:
            raise serializers.ValidationError('[offset] must be less than or equal 5000. (parameter.offset)')

        return offset

    @staticmethod
    def validate_product_no(product_no):
        try:
            return [int(no.strip()) for no in product_no.split(',')]
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[product_no] is invalid. (parameter.product_no)')

    @staticmethod
    def validate_custom_product_code(custom_product_code):
        try:
            return [code.strip() for code in custom_product_code.split(',')]
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[custom_product_code] is invalid. (parameter.custom_product_code)')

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


class RetrieveProductParamsSerializer(BaseSerializer):
    fields = serializers.CharField(required=False, help_text='Use the "fields" parameter to view specific details')
    embed = serializers.CharField(required=False, help_text='Use the "embed" parameter to view specific details')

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


class CountProductsQueryParamsSerializer(BaseSerializer):
    product_no = serializers.CharField(required=False, help_text='Count products based on product number, you can '
                                                                 'search multiple item with comma')
    product_name = serializers.CharField(required=False,
                                         help_text='Search for products of which names include the search query that '
                                                   'you enter. The search query is case-insensitive. You can search '
                                                   'multiple item with ,(comma)')
    product_code = serializers.CharField(required=False, help_text='You can search multiple item with ,(comma)')
    created_start_date = serializers.CharField(
        required=False,
        help_text='''Search for products added after the search start date. Must be used with a search end date. If the 
        start date is the same as the end date, results will be retrieved based on the date.''')
    created_end_date = serializers.CharField(
        required=False,
        help_text='''Search for products added before the search end date. Must be used with a search start date. If 
        the end date is the same as the start date, results will be retrieved based on the date.''')
    updated_start_date = serializers.CharField(
        required=False, help_text='''Search for products edited after the search start date. Must be 
        used with a search end date. If the start date is the same as the end date, results will be retrieved based on 
        the date.''')
    updated_end_date = serializers.CharField(
        required=False, help_text='''Search for products edited before the search end date. Must be 
        used with a search start date. If the end date is the same as the start date, results will be retrieved based 
        on the date.''')
    since_product_no = serializers.IntegerField(
        required=False,
        help_text='Search products from after a certain product number. Can search regardless of offset.')

    @staticmethod
    def validate_product_no(product_no):
        if product_no:
            try:
                return [int(item) for item in product_no.split(',')]
            except Exception as ex:
                print(ex)
                raise serializers.ValidationError('[product_no] is invalid. (parameter.product_no)')
        else:
            return product_no

    @staticmethod
    def validate_product_name(product_name):
        if product_name:
            try:
                return [item.strip() for item in product_name.split(',')]
            except Exception as ex:
                print(ex)
                raise serializers.ValidationError('[product_name] is invalid. (parameter.product_name)')
        else:
            return product_name

    @staticmethod
    def validate_product_code(product_code):
        if product_code:
            try:
                return [item.strip() for item in product_code.split(',')]
            except Exception as ex:
                print(ex)
                raise serializers.ValidationError('[product_code] is invalid. (parameter.product_code)')
        else:
            return product_code

    @staticmethod
    def validate_created_start_date(created_start_date):
        try:
            created_start_date = datetime.datetime.strptime(created_start_date, "%Y-%m-%d")
            return datetime.datetime.combine(created_start_date, datetime.time.min).timestamp()
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError(
                '[created_start_date] (Y-m-d) is invalid. (parameter.created_start_date)')

    @staticmethod
    def validate_created_end_date(created_end_date):
        try:
            created_end_date = datetime.datetime.strptime(created_end_date, "%Y-%m-%d")
            return datetime.datetime.combine(created_end_date, datetime.time.max).timestamp()
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[created_end_date] (Y-m-d) is invalid. (parameter.created_end_date)')

    @staticmethod
    def validate_updated_start_date(updated_start_date):
        try:
            updated_start_date = datetime.datetime.strptime(updated_start_date, "%Y-%m-%d")
            return datetime.datetime.combine(updated_start_date, datetime.time.min).timestamp()
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError(
                '[updated_start_date] (Y-m-d) is invalid. (parameter.updated_start_date)')

    @staticmethod
    def validate_updated_end_date(updated_end_date):
        try:
            updated_end_date = datetime.datetime.strptime(updated_end_date, "%Y-%m-%d")
            return datetime.datetime.combine(updated_end_date, datetime.time.max).timestamp()
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[updated_end_date] (Y-m-d) is invalid. (parameter.updated_end_date)')
