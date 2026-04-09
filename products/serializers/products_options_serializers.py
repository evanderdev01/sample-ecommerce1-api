import itertools
from django.db import transaction
from django.utils import timezone
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from products.models.products_options_models import ProductOptionItem, ProductOptionSet, ProductOptionColorchip
from products.models.products_variants_models import ErpComplexOption
from products.utils.constant import (
    CONST_MAPPING_PRODUCT_OPTION_TYPE, CONST_MAPPING_PRODUCT_OPTION_TYPE_REVERSE,
    CONST_MAPPING_PRODUCT_ADDITIONAL_OPTION_TYPE)
from products.utils.utils import generate_barcode
from utils.base_serializer import BaseModelSerializer, BaseSerializer, CustomBooleanField, CustomFloatField


class ProductOptionItemsSerializer(BaseModelSerializer):
    option_code = serializers.IntegerField(source='no', help_text='Option code')
    option_name = serializers.SerializerMethodField(help_text='Option name')

    required_option = serializers.SerializerMethodField(help_text='Required option')
    option_display_type = serializers.SerializerMethodField(help_text='Option display type')

    option_value = serializers.SerializerMethodField(help_text='Option value')

    @extend_schema_field({'type': 'string', 'example': ''})
    def get_option_name(self, obj):
        return self.context['option_set_mapping'].get(obj.opno, {}).get('name', None)

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_required_option(self, obj):
        required_option = self.context['option_set_mapping'].get(obj.opno, {}).get('necessary', None)
        return 'T' if required_option == 'Y' else 'F'

    @extend_schema_field({'type': 'string', 'example': None})
    def get_option_display_type(self, obj):
        option_display_type = self.context['option_set_mapping'].get(obj.opno, {}).get('otype', None)

        return CONST_MAPPING_PRODUCT_OPTION_TYPE.get(option_display_type, None)

    @extend_schema_field({'type': 'string', 'example': None})
    def get_option_value(self, obj):
        option_value = []
        option_chip = self.context['opt_color_chip_mapping'].get(obj.chip_idx, {})

        upfile1 = option_chip.get("upfile1", None)
        updir = option_chip.get("updir", None)
        code = option_chip.get("code", None)

        # for chip in option_chip:
        option_value.append({
            "option_image_file": upfile1,
            "option_link_image": updir + "/" + upfile1
            if updir and upfile1 else None,
            "option_color": code,
            "option_text": obj.iname,
            "value_no": None,
            "additional_amount": f"{obj.add_price:.2f}",
        })
        return option_value

    class Meta:
        model = ProductOptionItem
        fields = [
            "option_code", "option_name", "required_option", "option_display_type", "option_value",
        ]


class ProductAdditionalOptionItemsSerializer(BaseModelSerializer):
    additional_option_name = serializers.SerializerMethodField(help_text='Additional option name')
    required_additional_option = serializers.SerializerMethodField(help_text='Required additional option')
    additional_option_text_length = serializers.IntegerField(
        source='max_val', help_text='Additional option text length')

    @extend_schema_field({'type': 'string', 'example': None})
    def get_additional_option_name(self, obj):
        return self.context['additional_option_set_mapping'].get(obj.opno, {}).get('name', None)
        # return None

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_required_additional_option(self, obj):
        required_additional_option = self.context['additional_option_set_mapping'].get(obj.opno, {}).get(
            'necessary', None)
        return 'T' if required_additional_option == 'Y' else 'F'

    class Meta:
        model = ProductOptionItem
        fields = [
            "additional_option_name", "required_additional_option", "additional_option_text_length",
        ]


class ProductOptionSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(
        read_only=True, default=1,
        help_text="A unique number assigned to a store using the default store language or other languages")
    product_no = serializers.SerializerMethodField(
        help_text="System assigned code. This code cannot be duplicated.")
    has_option = serializers.SerializerMethodField(help_text='Whether product has option')

    option_type = serializers.CharField(  # Not implemented
        read_only=True, default='E')
    option_list_type = serializers.CharField(  # Not implemented
        read_only=True, default='S')

    option_preset_code = serializers.SerializerMethodField(help_text="""Option set code

If you use the linked with product option, enter the option preset code.""")

    options = serializers.SerializerMethodField(help_text='Options')

    select_one_by_option = serializers.CharField(  # Not implemented
        read_only=True, default="F")
    option_preset_name = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    use_additional_option = serializers.SerializerMethodField(help_text="""Whether use additional option

T: Use
F: Do not use""")
    additional_options = serializers.SerializerMethodField(help_text='Additional options')

    use_attached_file_option = serializers.CharField(  # Not implemented
        read_only=True, default="F")
    attached_file_option = serializers.JSONField(  # Not implemented
        read_only=True, default={"option_name": None, "required": None, "size_limit": None})

    @extend_schema_field({'type': 'integer', 'example': 1})
    def get_product_no(self, obj):

        return int(self.context['product_no'])

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_has_option(self, obj):
        return 'T' if obj else 'F'

    @extend_schema_field({'type': 'string', 'example': []})
    def get_option_preset_code(self, obj):
        return list(set([item.opno for item in obj])) if obj else None

    @extend_schema_field({'type': 'string', 'format': 'binary', 'example': []})
    def get_additional_options(self, obj):
        if self.get_use_additional_option(obj) == 'F':
            return [
                {
                    "additional_option_name": None,
                    "required_additional_option": "F",
                    "additional_option_text_length": None,
                }
            ]
        additional_options_serializer = ProductAdditionalOptionItemsSerializer(
            instance=obj, many=True,
            context={
                'additional_option_set_mapping': self.context['additional_option_set_mapping'],
                # 'use_additional_option': self.get_use_additional_option(obj),
            })

        empty_addtional_option = {
            "additional_option_name": None,
            "required_additional_option": "F",
            "additional_option_text_length": 0
        }

        additional_option_response = [additional_option for additional_option in additional_options_serializer.data
                                      if additional_option != empty_addtional_option]

        return additional_option_response

    @extend_schema_field({'type': 'string', 'format': 'binary', 'example': []})
    def get_options(self, obj):
        option_set_mapping = self.context['option_set_mapping']
        option_obj = obj.filter(opno__in=option_set_mapping.keys())
        options_serializer = ProductOptionItemsSerializer(
            instance=option_obj, many=True,
            context={
                'option_set_mapping': option_set_mapping,
                'opt_color_chip_mapping': self.context['opt_color_chip_mapping'],
            })
        return options_serializer.data

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_use_additional_option(self, obj):

        try:
            option_preset_code = self.get_option_preset_code(obj)
            if not option_preset_code:
                return 'F'
            for opno in option_preset_code:

                if self.context['additional_option_set_mapping'].get(opno, {}).get('otype', None) in ('4A', '4B'):
                    return 'T'
            return 'F'
        except Exception as ex:
            print('Error get use additional option:', ex)
            return 'F'

    def __init__(self, *args, **kwargs):
        fields = kwargs.pop("fields", None)

        if fields:
            for item in dict(self.fields):
                if item not in fields:
                    self.fields.pop(item)

        super().__init__(*args, **kwargs)

    class Meta:
        model = ProductOptionItem
        fields = ["shop_no", "product_no", "has_option", "option_type", "option_list_type", "option_preset_code",
                  "options", "select_one_by_option", "option_preset_name", "use_additional_option",
                  "additional_options", "use_attached_file_option", "attached_file_option",]


class ListOptionsQueryParamsSerializer(BaseSerializer):
    fields = serializers.CharField(required=False, help_text='Use the "fields" parameter to view specific details')
    embed = serializers.CharField(
        required=False, help_text='Retrieve an order with embed')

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


class ProductOptionItemValueCreateSerializer(BaseSerializer):
    option_text = serializers.CharField(source='iname', help_text='Option text')
    additional_amount = CustomFloatField(
        required=False, default=0, source='add_price', help_text='Additional amount')
    value_no = serializers.IntegerField(default=None, read_only=True)
    option_image_file = serializers.CharField(required=False, allow_blank=True, default='',
                                              help_text='Option image file')
    option_link_image = serializers.CharField(required=False, allow_blank=True, default='',
                                              help_text='Option link image')
    option_color = serializers.CharField(required=False, allow_blank=True, default='', help_text='Option code')

    def validate(self, data):
        option_image_file = data.get('option_image_file', '')
        option_color = data.get('option_color', '')
        if option_image_file:
            data['type'] = 'file'
            data['updir'], data['upfile1'] = option_image_file.rsplit("/", 1)

        elif option_color:
            data['type'] = 'code'
        else:
            data['type'] = ''
        data['reg_date'] = timezone.now().timestamp()

        return data


class ProductAdditionalOptionItemCreateSerializer(BaseSerializer):
    additional_option_name = serializers.CharField(source='name', help_text='Option name')

    required_additional_option = CustomBooleanField(
        inpfname='required_additional_option', source='necessary', required=True,
        help_text='Required additional option')
    additional_option_text_length = serializers.IntegerField(
        source='max_val', required=True, help_text='Additional option text length')

    @staticmethod
    def validate_additional_option_text_length(additional_option_text_length):
        if additional_option_text_length < 0:
            raise serializers.ValidationError(
                '[additional_option_text_length] cannot less than 0. (parameter.additional_option_text_length)')
        return additional_option_text_length


class ProductOptionItemCreateSerializer(BaseSerializer):
    option_name = serializers.CharField(source='name', help_text='Option name')
    option_display_type = serializers.CharField(source='otype', help_text='Option display type')
    option_value = ProductOptionItemValueCreateSerializer(many=True, help_text='Option value')

    @staticmethod
    def validate_option_value(option_value):
        if not option_value:
            raise serializers.ValidationError('[option_value] is required. (parameter.option_value)')

        return option_value

    @staticmethod
    def validate_option_display_type(option_display_type):
        if option_display_type not in CONST_MAPPING_PRODUCT_OPTION_TYPE_REVERSE.keys():
            raise serializers.ValidationError('[option_display_type] is invalid. (parameter.option_display_type)')
        return CONST_MAPPING_PRODUCT_OPTION_TYPE_REVERSE[option_display_type]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['option_display_type'] = CONST_MAPPING_PRODUCT_OPTION_TYPE[instance['otype']]
        return data


class ProductOptionCreateSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(read_only=True, default=1, help_text="Shop number")

    product_no = serializers.SerializerMethodField(help_text="Product number")
    option_type = serializers.CharField(  # Not implemented
        read_only=True, default='E', help_text='Option type')
    option_list_type = serializers.CharField(  # Not implemented
        read_only=True, default='S')

    option_preset_code = serializers.CharField(read_only=True, default="")
    select_one_by_option = serializers.CharField(  # Not implemented
        read_only=True, default="F")
    option_preset_name = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    has_option = CustomBooleanField(
        inpfname='has_option', required=False, default='Y', help_text='Whether product has option')
    # option_list_type = serializers.CharField(source='', default='S', help_text='Option list type')
    options = ProductOptionItemCreateSerializer(many=True, help_text='Options')
    use_additional_option = CustomBooleanField(
        inpfname='use_additional_option', required=False, default='N',
        help_text='Whether product use additional option')
    additional_options = ProductAdditionalOptionItemCreateSerializer(
        many=True, required=False, help_text='Additional options')

    use_attached_file_option = serializers.CharField(  # Not implemented
        read_only=True, default="F")
    attached_file_option = serializers.JSONField(  # Not implemented
        read_only=True, default={"option_name": None, "required": None, "size_limit": None})

    @extend_schema_field({'type': 'integer', 'example': 1})
    def get_product_no(self, obj):
        return int(self.context['product_no'])

    @extend_schema_field({'type': 'string', 'example': 'T'})
    def validate_has_option(self, has_option):
        if has_option == 'N':
            raise serializers.ValidationError('[has_option] can not set to `F` in create option. (parameter.has_option)')
        return has_option

    def validate_options(self, options):
        if not isinstance(options, list):
            raise serializers.ValidationError({'options': '[options] is invalid. (parameter.options)'})

        # Step 1: Validate uniqueness within the request
        option_names = [option.get('name') for option in options]
        if len(option_names) != len(set(option_names)):
            raise serializers.ValidationError("[option_name] must be unique in the request (parameter.option_name)")

        existing_opt_names = ProductOptionSet.objects.filter(
            name__in=option_names, pno=self.context['product_no'],
            otype__in=CONST_MAPPING_PRODUCT_OPTION_TYPE
        ).values_list('name', flat=True)

        if existing_opt_names:
            raise serializers.ValidationError(
                f"[{', '.join(existing_opt_names)}] option name already exist with this product. "
                f"(parameter.option_name)")

        return options

    def validate_additional_options(self, additional_options):
        if not isinstance(additional_options, list):
            raise serializers.ValidationError({'additional_options': '[additional_options] is invalid. '
                                                                     '(parameter.additional_options)'})

        additional_option_names = [option.get('name') for option in additional_options]
        if len(additional_option_names) != len(set(additional_option_names)):
            raise serializers.ValidationError("[additional_option_name] must be unique in the request."
                                              " (parameter.additional_option_name)")

        existing_opt_names = ProductOptionSet.objects.filter(
            name__in=additional_option_names, pno=self.context['product_no'],
            otype__in=CONST_MAPPING_PRODUCT_ADDITIONAL_OPTION_TYPE).values_list('name', flat=True)
        if existing_opt_names:
            raise serializers.ValidationError(
                f"[{', '.join(existing_opt_names)}] additional option name already exist with this product. "
                f"(parameter.additional_option_name)")

        return additional_options

    def validate(self, data):
        if data['has_option'] == 'Y':
            if 'options' not in data:
                raise serializers.ValidationError('[options] is required when has_option. (parameter.options)')
            if not data['options']:
                raise serializers.ValidationError('[options] is invalid". (parameter.options)')

        if data['use_additional_option'] == 'Y':
            if 'additional_options' not in data:
                raise serializers.ValidationError('[additional_options] is required when has_additional_option is `T`. '
                                                  '(parameter.additional_options)')
            if not data['additional_options']:
                raise serializers.ValidationError('[additional_options] is invalid. (parameter.additional_options)')
        else:
            additional_options = data.get('additional_options', None)

            if additional_options:
                raise serializers.ValidationError(
                    {'additional_options': "[additional_options] cannot be used when has_additional_option is `F`. "
                                           "(parameter.additional_options)"})

        return data

    def create(self, validated_data):
        option_sets = []
        option_items = []
        option_chips = []
        option_names = [option['name'] for option in validated_data['options']]
        for option in validated_data['options']:
            option_sets.append(
                ProductOptionSet(
                    name=option['name'],
                    necessary='Y',
                    otype=option['otype'],
                    how_cal='1',
                    deco_use='N',
                    deco1=None,
                    deco2=None,
                    unit='',
                    items=None,
                    pno=self.context['product_no'],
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
                    ori_no=0))

            option_items.extend([{
                "name": option['name'],
                "pno": self.context['product_no'],
                "iname": item['iname'],
                "add_price": item['add_price'],
                "ea": 0,
                "max_val": 0,
                "min_val": 0,
                "add_price_option": 0,
                "min_area": 0,
                "min_area_option": "N",
                "sort": 0,
                "reg_date": timezone.now().timestamp(),
                "hidden": "N",
                "ds_opt": None,
                "chip_idx": 0,
                "complex_no": 0,
                "ori_no": 0

            } for item in option['option_value']])

            option_chips.extend([ProductOptionColorchip(
                type=item['type'],
                code=item.get('option_color', ''),
                name=item['iname'],
                updir=item.get('updir', ''),
                upfile1=item.get('upfile1', ''),
                w1=0,
                h1=0,
                reg_date=item['reg_date']) for item in option['option_value'] if item['type'] != ''])

        color_chip_mapping = {}

        with transaction.atomic():
            ProductOptionSet.objects.bulk_create(option_sets)
            option_sets = ProductOptionSet.objects.filter(
                pno=self.context['product_no'], name__in=option_names,
                otype__in=CONST_MAPPING_PRODUCT_OPTION_TYPE).values('no', 'name')
            option_sets_mapping = {option['name']: option['no'] for option in option_sets}
            for color_chip in option_chips:
                color_chip.save()
                color_chip_mapping.update({color_chip.name: color_chip.no})

            for option_item in option_items:
                option_item['opno'] = option_sets_mapping.get(option_item.pop('name'))
                option_item['chip_idx'] = color_chip_mapping.get(option_item['iname'], 0)

            option_items = [ProductOptionItem(**option_item) for option_item in option_items]
            ProductOptionItem.objects.bulk_create(option_items)

            options_set_items = []

            option_set_nos = ProductOptionSet.objects.filter(pno=self.context['product_no']).exclude(
                otype__in=('4A', '4B')).values_list('no', flat=True).distinct()
            for opno in option_set_nos:
                option_items = ProductOptionItem.objects.filter(
                    pno=self.context['product_no'], opno=opno).values_list('no', flat=True).distinct()
                options_set_items.append(option_items)
            ProductOptionItem.objects.filter(pno=self.context['product_no']).values('iname').distinct()

            combinations = itertools.product(*options_set_items)
            formatted_combinations = ['_' + '_'.join(str(option) for option in combo) + '_' for combo in combinations]
            variants = [
                ErpComplexOption(
                    barcode=generate_barcode(),
                    sku='',
                    pno=self.context['product_no'],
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

        additional_options = validated_data.get('additional_options', None)

        additional_option_sets = []
        additional_option_items = []
        additional_option_names = []

        if validated_data.get('use_additional_option', 'N') == 'Y' and additional_options:
            for additional_option in additional_options:
                additional_option_names.append(additional_option['name'])
                additional_option_sets.append(
                    ProductOptionSet(
                        name=additional_option['name'],
                        necessary=additional_option['necessary'],
                        otype='4A',
                        how_cal='1',
                        deco_use='N',
                        deco1=None,
                        deco2=None,
                        unit='',
                        items=None,
                        pno=self.context['product_no'],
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
                        ori_no=0))

                additional_option_items.extend([{
                    "pno": self.context['product_no'],
                    "iname": additional_option['name'],
                    "add_price": 0,
                    "ea": 0,
                    "max_val": additional_option['max_val'],
                    "min_val": 0,
                    "add_price_option": 0,
                    "min_area": 0,
                    "min_area_option": "N",
                    "sort": 0,
                    "reg_date": timezone.now().timestamp(),
                    "hidden": "N",
                    "ds_opt": None,
                    "chip_idx": 0,
                    "complex_no": 0,
                    "ori_no": 0
                }])

            with transaction.atomic():
                ProductOptionSet.objects.bulk_create(additional_option_sets)
                additional_option_sets = ProductOptionSet.objects.filter(
                    pno=self.context['product_no'], name__in=additional_option_names,
                    otype__in=CONST_MAPPING_PRODUCT_ADDITIONAL_OPTION_TYPE).values('no', 'name')
                additional_option_sets_mapping = {option['name']: option['no'] for option in additional_option_sets}
                for additional_option_item in additional_option_items:
                    additional_option_item['opno'] = additional_option_sets_mapping.get(
                        additional_option_item['iname'])

                additional_option_items = [ProductOptionItem(**additional_option_item) for additional_option_item in
                                           additional_option_items]
                ProductOptionItem.objects.bulk_create(additional_option_items)

        return validated_data

    class Meta:
        model = ProductOptionItem
        fields = ["shop_no", "product_no", "option_type", "option_list_type", "option_preset_code",
                  "select_one_by_option", "option_preset_name", "has_option", "options", "use_additional_option",
                  "additional_options", "use_attached_file_option", "attached_file_option",
                  ]


class ProductOptionItemUpdateSerializer(BaseSerializer):
    option_name = serializers.CharField(source='name', help_text='Option name')
    option_display_type = serializers.CharField(required=False, source='otype', help_text='Option display type')
    option_value = ProductOptionItemValueCreateSerializer(many=True, help_text='Option value')


class ProductOptionUpdateSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(read_only=True, default=1, help_text="Shop number")
    option_type = serializers.CharField(  # Not implemented
        read_only=True, default='E', help_text='Option type')
    option_list_type = serializers.CharField(  # Not implemented
        read_only=True, default='S')
    original_options = ProductOptionItemUpdateSerializer(many=True, help_text='Original options')
    options = ProductOptionItemUpdateSerializer(many=True, help_text='Options')

    use_additional_option = CustomBooleanField(
        inpfname='use_additional_option', required=False, default=None,
        help_text='Whether product use additional option')

    additional_options = ProductAdditionalOptionItemCreateSerializer(
        many=True, required=False, help_text='Additional options'
    )

    def validate(self, data):
        if 'options' not in data:
            raise serializers.ValidationError({'options': '[options] is required. (parameter.options)'})

        if not data['options']:
            raise serializers.ValidationError({'options': '[options] is invalid. (parameter.options)'})

        if 'original_options' not in data:
            raise serializers.ValidationError(
                {'original_options': '[original_options] is required. (parameter.original_options)'})

        original_options = data.get('original_options', None)

        if not original_options:
            raise serializers.ValidationError(
                {'original_options': '[original_options] is invalid. (parameter.original_options)'})

        for original_option in original_options:
            try:
                opno = ProductOptionSet.objects.only('no').get(
                    name=original_option['name'], pno=self.context['product_no'],
                    otype__in=CONST_MAPPING_PRODUCT_OPTION_TYPE
                ).no
            except:
                raise serializers.ValidationError(
                    {'original_options': f'[original_options] option_name = {original_option["name"]} is not found. '
                                         f'(parameter.original_options)'})
            for original_option_item in original_option['option_value']:
                if not ProductOptionItem.objects.filter(
                        iname=original_option_item['iname'], pno=self.context['product_no'], opno=opno).exists():
                    raise serializers.ValidationError(
                        {'original_options': f'[original_options] option_value = {original_option_item["iname"]} '
                                             f'is not found. (parameter.original_options)'})

        use_additional_option = data.get('use_additional_option', None)

        if use_additional_option == 'Y':
            if 'additional_options' not in data:
                raise serializers.ValidationError('[additional_options] is required when has_additional_option. '
                                                  '(parameter.additional_options)')
            if not data['additional_options']:
                raise serializers.ValidationError('[additional_options] is invalid. (parameter.additional_options)')
        else:
            additional_options = data.get('additional_options', None)

            if additional_options:
                raise serializers.ValidationError(
                    {'additional_options': "[additional_options] the function cannot be used."
                                           "(parameter.additional_options)"})
            if use_additional_option == 'N':
                del_option_set = ProductOptionSet.objects.only('no').filter(
                    pno=self.context['product_no'], otype__in=('4A', '4B'))
                del_opnos = [op.no for op in del_option_set]

                with transaction.atomic():
                    ProductOptionItem.objects.filter(pno=self.context['product_no'], opno__in=del_opnos).delete()
                    del_option_set.delete()



        return data

    def update(self, instance, validated_data):
        original_options = validated_data['original_options']
        options = validated_data['options']

        for original_option, option in zip(original_options, options):
            option_set = ProductOptionSet.objects.filter(
                name=original_option['name'], pno=self.context['product_no'],
                otype__in=CONST_MAPPING_PRODUCT_OPTION_TYPE
            )

            opno = option_set.first().no

            option_set.update(name=option['name'])

            for original_option_item, option_item in zip(original_option['option_value'], option['option_value']):
                option_type = option_item.get('type', '')
                option_color = option_item.get('option_color', '')
                updir = option_item.get('updir', '')
                upfile1 = option_item.get('upfile1', '')
                update_data = {
                    "iname": option_item['iname']
                }
                if option_type:
                    chip_idx = ProductOptionColorchip.objects.get_or_create(
                        type=option_type, code=option_color, name=option_item['iname'], updir=updir, upfile1=upfile1,
                        defaults={
                            "w1": 0, "h1": 0, "reg_date": timezone.now().timestamp()}
                    )[0].no
                    update_data.update(chip_idx=chip_idx)

                ProductOptionItem.objects.filter(
                    iname=original_option_item['iname'], pno=self.context['product_no'], opno=opno
                ).update(**update_data)

        use_additional_option = validated_data.get('use_additional_option', 'N')

        if use_additional_option == 'Y':
            additional_option_names = []
            additional_option_sets = []
            additional_option_items = []

            additional_options = validated_data.get('additional_options', None)
            if additional_options:
                for additional_option in additional_options:
                    additional_option_names.append(additional_option['name'])
                    additional_option_sets.append(
                        ProductOptionSet(
                            name=additional_option['name'],
                            necessary=additional_option['necessary'],
                            otype='4A',
                            how_cal='1',
                            deco_use='N',
                            deco1=None,
                            deco2=None,
                            unit='',
                            items=None,
                            pno=self.context['product_no'],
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
                            ori_no=0))

                    additional_option_items.extend([{
                        "pno": self.context['product_no'],
                        "iname": additional_option['name'],
                        "add_price": 0,
                        "ea": 0,
                        "max_val": additional_option['max_val'],
                        "min_val": 0,
                        "add_price_option": 0,
                        "min_area": 0,
                        "min_area_option": "N",
                        "sort": 0,
                        "reg_date": timezone.now().timestamp(),
                        "hidden": "N",
                        "ds_opt": None,
                        "chip_idx": 0,
                        "complex_no": 0,
                        "ori_no": 0
                    }])

                with transaction.atomic():
                    ProductOptionSet.objects.bulk_create(additional_option_sets)
                    additional_option_sets = ProductOptionSet.objects.filter(
                        pno=self.context['product_no'], name__in=additional_option_names,
                        otype__in=CONST_MAPPING_PRODUCT_ADDITIONAL_OPTION_TYPE).values('no', 'name')
                    additional_option_sets_mapping = {option['name']: option['no'] for option in additional_option_sets}
                    for additional_option_item in additional_option_items:
                        additional_option_item['opno'] = additional_option_sets_mapping.get(
                            additional_option_item['iname'])

                    additional_option_items = [ProductOptionItem(**additional_option_item) for additional_option_item in
                                               additional_option_items]
                    ProductOptionItem.objects.bulk_create(additional_option_items)


        return instance

    class Meta:
        model = ProductOptionItem
        fields = ["shop_no", "option_type", "option_list_type", "original_options", "options",
                  "use_additional_option", "additional_options"]
