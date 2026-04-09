from django.utils import timezone
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from categories.models import Category
from django.db import models

from utils.base_serializer import BaseSerializer, BaseModelSerializer, CustomBooleanField


class CategorySerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(
        allow_null=True, default=1,
        help_text='A unique number assigned to a store using the default store language or other languages')
    category_no = serializers.IntegerField(
        source='no', required=False, help_text="Category number of the category you want to read"
    )
    category_depth = serializers.IntegerField(
        source='level', min_value=1, max_value=4, help_text='Category number of the category you want to read')
    parent_category_no = serializers.SerializerMethodField(help_text='Parent Category Number')
    category_name = serializers.CharField(source='name', help_text='Category name')
    display_type = serializers.SerializerMethodField(
        help_text="""Display setting

Whether the product category is displayed either on the PC store, mobile store, or on both stores.

A: PC + Mobile
P: PC
M: Mobile
F: Not Used"""
    )
    # private = CustomBooleanField(inpfname='private', required=False, default='N',
    #                              help_text='Whether the category is private or not')
    full_category_name = serializers.SerializerMethodField(
        help_text='The names of all parent categories to which the product category belongs.')
    full_category_no = serializers.SerializerMethodField(
        help_text='This shows the category numbers of all parent categories that the current category belongs to.')
    root_category_no = serializers.SerializerMethodField(
        help_text='The category number of the main category to which the category belongs')

    use_main = serializers.CharField(  # not implemented
        read_only=True, default=None, help_text='Main classification display status')
    use_display = serializers.CharField(  # not implemented
        read_only=True, default=None, help_text='Display status')
    display_order = serializers.CharField(  # not implemented
        read_only=True, default=None, help_text='The order in which the admin has placed product categories')
    soldout_product_display = serializers.CharField(  # not implemented
        read_only=True, default=None,
        help_text="""Sold-out product display status""")
    sub_category_product_display = serializers.CharField(  # not implemented
        read_only=True, default=None,
        help_text="""Sub-category Product display status""")
    hashtag_product_display = serializers.CharField(  # not implemented
        read_only=True, default=None,
        help_text="""Hashtag based product display""")
    hash_tags = serializers.CharField(  # not implemented
        read_only=True, default=None,
        help_text="""Hashtag""")
    product_display_scope = serializers.CharField(  # not implemented
        read_only=True, default=None,
        help_text="""Category display scope""")
    product_display_type = serializers.CharField(  # not implemented
        read_only=True, default=None,
        help_text="""Category display method""")
    product_display_key = serializers.CharField(  # not implemented
        read_only=True, default=None,
        help_text="""Category display key""")
    product_display_sort = serializers.CharField(  # not implemented
        read_only=True, default=None,
        help_text="""Category display order""")
    product_display_period = serializers.CharField(  # not implemented
        read_only=True, default=None,
        help_text="""Category display period""")
    normal_product_display_type = serializers.CharField(  # not implemented
        read_only=True, default=None,
        help_text="""Category display method""")
    normal_product_display_key = serializers.CharField(  # not implemented
        read_only=True, default=None,
        help_text="""Category display key""")
    normal_product_display_sort = serializers.CharField(  # not implemented
        read_only=True, default=None,
        help_text="""Category display order""")
    normal_product_display_period = serializers.CharField(  # not implemented
        read_only=True, default=None,
        help_text="Category display period")
    recommend_product_display_type = serializers.CharField(  # not implemented
        read_only=True, default=None,
        help_text="Category display method")
    recommend_product_display_key = serializers.CharField(  # not implemented
        read_only=True, default=None,
        help_text="Category display key")
    recommend_product_display_sort = serializers.CharField(  # not implemented
        read_only=True, default=None,
        help_text="Category display order")
    recommend_product_display_period = serializers.CharField(  # not implemented
        read_only=True, default=None,
        help_text="Category display period")
    new_product_display_type = serializers.CharField(  # not implemented
        read_only=True, default=None,
        help_text="Category display method")
    new_product_display_key = serializers.CharField(  # not implemented
        read_only=True, default=None,
        help_text="Category display key")
    new_product_display_sort = serializers.CharField(  # not implemented
        read_only=True, default=None,
        help_text="""Category display order""")
    new_product_display_period = serializers.CharField(  # not implemented
        read_only=True, default=None,
        help_text="Category display period")

    access_authority = serializers.SerializerMethodField(
        source='access_member', help_text="""permission to access

F : for everyone
T : members only
G : for specific member group only
A : for specific operator"""
    )

    @extend_schema_field({'type': 'string'})
    def validate_display_type(self, display_type):
        if display_type not in ('A', 'M', 'P', 'F'):
            raise serializers.ValidationError(f'[display_type] is invalid. (parameter.display_type)')
        return display_type

    @extend_schema_field({'type': 'string'})
    def get_display_type(self, obj):
        if obj.hidden == 'Y' and obj.mobile_hidden == 'Y':
            return 'F'  # Not Used
        elif obj.hidden == 'Y':
            return 'M'  # PC
        elif obj.mobile_hidden == 'Y':
            return 'P'  # Mobile
        else:
            return 'A'  # PC+Mobile

    @extend_schema_field({'type': 'integer'})
    def get_parent_category_no(self, obj):
        if obj.level == "4":
            return obj.small
        elif obj.level == "3":
            return obj.mid
        elif obj.level == "2":
            return obj.big
        else:
            return 0

    @extend_schema_field(
        {'type': "string", 'format': 'binary', 'example': {"1": "string", "2": "string", "3": "string", "4": "string"}}
    )
    def get_full_category_name(self, obj):
        if obj.level == "1":
            return {
                "1": obj.name,
                "2": None,
                "3": None,
                "4": None
            }
        elif obj.level == "2":
            parent_name = Category.objects.only("name").get(no=obj.big).name
            return {
                "1": parent_name,
                "2": obj.name,
                "3": None,
                "4": None
            }
        elif obj.level == "3":
            category_queryset = Category.objects.only("name").filter(no__in=(obj.big, obj.mid))
            return {
                "1": category_queryset[0].name,
                "2": category_queryset[1].name,
                "3": obj.name,
                "4": None
            }
        elif obj.level == "4":
            category_queryset = Category.objects.only("name").filter(no__in=(obj.big, obj.mid, obj.small))
            return {
                "1": category_queryset[0].name,
                "2": category_queryset[1].name,
                "3": category_queryset[2].name,
                "4": obj.name,
            }
        else:
            return {
                "1": None,
                "2": None,
                "3": None,
                "4": None,
            }

    @extend_schema_field({'type': "string", 'format': 'binary',
                          'example': {"1": 0, "2": 0, "3": 0, "4": 0}}
                         )
    def get_full_category_no(self, obj):
        if obj.level == "1":
            return {"1": obj.no, "2": None, "3": None, "4": None}
        elif obj.level == "2":
            return {"1": obj.big, "2": obj.no, "3": None, "4": None}
        elif obj.level == "3":
            return {"1": obj.big, "2": obj.mid, "3": obj.no, "4": None}
        elif obj.level == "4":
            return {"1": obj.big, "2": obj.mid, "3": obj.small, "4": obj.no}
        else:
            return {"1": None, "2": None, "3": None, "4": None}

    @extend_schema_field({'type': 'integer'})
    def get_root_category_no(self, obj):
        if obj.level == "1":
            return obj.no
        return obj.big

    @extend_schema_field({'type': 'string'})
    def get_access_authority(self, obj):
        return "G" if obj.access_member else "F"

    def __init__(self, *args, **kwargs):
        fields = kwargs.pop("fields", None)

        if fields:
            for item in dict(self.fields):
                if item not in fields:
                    self.fields.pop(item)

        super().__init__(*args, **kwargs)

    class Meta:
        model = Category
        fields = ['shop_no', 'category_no', 'category_depth', 'parent_category_no', 'category_name', 'display_type',
                  'full_category_name', 'full_category_no', 'root_category_no', 'use_main', 'use_display',
                  'display_order', 'soldout_product_display', 'sub_category_product_display',
                  'hashtag_product_display', 'hash_tags', 'product_display_scope', 'product_display_type',
                  'product_display_key', 'product_display_sort', 'product_display_period',
                  'normal_product_display_type', 'normal_product_display_key', 'normal_product_display_sort',
                  'normal_product_display_period', 'recommend_product_display_type', 'recommend_product_display_key',
                  'recommend_product_display_sort', 'recommend_product_display_period', 'new_product_display_type',
                  'new_product_display_key', 'new_product_display_sort', 'new_product_display_period',
                  'access_authority']


class CategoryCreateSerializer(BaseSerializer):
    shop_no = serializers.IntegerField(
        allow_null=True, default=1,
        help_text='A unique number assigned to a store using the default store language or other languages')
    category_no = serializers.IntegerField(
        source='no', required=False, help_text="Category number of the category you want to read"
    )
    parent_category_no = serializers.IntegerField(default=0, source='big', help_text='Parent Category Number')
    category_name = serializers.CharField(
        source='name', help_text='Category name', max_length=100,
        error_messages={'max_length': '[category_name] cannot have more than 100 characters. '
                                      '(parameter.category_name)'})
    display_type = serializers.CharField(
        default='A', source='hidden', help_text="""Display setting

Whether the product category is displayed either on the PC store, mobile store, or on both stores.

A: PC + Mobile
P: PC
M: Mobile
F: Not Used""")
    # private = CustomBooleanField(inpfname='private', required=False, default='N',
    #                              help_text='Whether the category is private or not')

    @staticmethod
    def validate_display_type(display_type):
        if display_type not in ('A', 'M', 'P', 'F'):
            raise serializers.ValidationError('[display_type] is invalid. (parameter.display_type)')
        return display_type

    def validate(self, data):
        if data['big'] == 0:
            data['level'] = 1
            return data
        try:
            parent = Category.objects.only('level', 'big', 'mid', 'no').get(no=data['big'])
            parent_level = int(parent.level)
            if parent_level > 3:
                raise serializers.ValidationError({
                    'parent_category_no': '[parent_category_no] is invalid. (parameter.parent_category_no)'})

        except Exception as ex:
            print("Error parent_category not found:", ex)
            raise serializers.ValidationError({
                'parent_category_no': '[parent_category_no] is invalid. (parameter.parent_category_no)'})

        data['level'] = str(parent_level + 1)

        if data['level'] == "3":
            data.update({'big': parent.big, 'mid': parent.no})

        if data['level'] == "4":
            data.update({'big': parent.big, 'mid': parent.mid, 'small': parent.no})

        return data

    class Meta:
        model = Category
        fields = ['shop_no', 'parent_category_no', 'category_name', 'display_type']

    def create(self, validated_data):
        max_sort_value = Category.objects.aggregate(models.Max('sort'))['sort__max']
        new_sort_value = max_sort_value + 1 if max_sort_value is not None else 1
        return Category.objects.create(
            name=validated_data.get('name'),
            code='',
            big=validated_data.get('big', 0),
            mid=validated_data.get('mid', 0),
            small=validated_data.get('small', 0),
            level=validated_data.get('level'),
            prd_type='1',
            hidden='N' if validated_data.get('hidden', 'F') in ('A', 'P') else 'Y',
            mobile_hidden='N' if validated_data.get('hidden', 'F') in ('A', 'M') else 'Y',
            access_member='',
            cols='4',
            rows='4',
            cut_title=0,
            template='',
            use_top='N',
            top_prd='',
            ctype=1,
            total_item=0,
            sort=new_sort_value,
            add_cont1='',
            no_access_page='',
            no_access_msg='',
            no_buy_msg='',
            private='N',
            # private=validated_data.get('private', 'N'),
            updir='',
            upfile1='',
            reg_date=timezone.now()
        ).no


class CategoryUpdateSerializer(BaseSerializer):
    category_name = serializers.CharField(source='name', help_text='Category name')
    display_type = serializers.CharField(source='hidden', help_text="""Display setting

Whether the product category is displayed either on the PC store, mobile store, or on both stores.

A: PC + Mobile
P: PC
M: Mobile
F: Not Used""")

    # private = CustomBooleanField(inpfname='private', required=False, default='N',
    #                              help_text='Whether the category is private or not')

    @staticmethod
    def validate_display_type(display_type):
        if display_type not in ('A', 'M', 'P', 'F'):
            raise serializers.ValidationError('[display_type] is invalid. (parameter.display_type)')
        return display_type

    class Meta:
        model = Category
        fields = ['category_name', 'display_type',
                  # 'private'
                  ]

    def update(self, instance, validated_data):
        display_type = validated_data.get('hidden', None)
        instance.name = validated_data.get('name', instance.name)
        instance.hidden = ('N' if display_type in ('A', 'P') else 'Y') if display_type else instance.hidden
        instance.mobile_hidden = ('N' if display_type in ('A', 'M') else 'Y') \
            if display_type else instance.mobile_hidden
        # instance.private = validated_data.get('private', instance.private)
        instance.save()
        return instance.no


class ListCategoriesRequestSerializer(BaseSerializer):
    category_no = serializers.IntegerField(required=False, help_text="Category number of the category you want to read")
    fields = serializers.CharField(required=False, help_text='Use the "fields" parameter to view specific details')

    @staticmethod
    def validate_fields(fields):
        try:
            return [field.strip() for field in fields.split(',')]
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[fields] is invalid. (parameter.fields)')


class RetrieveCategoryParamsSerializer(BaseSerializer):
    fields = serializers.CharField(required=False, help_text='Use the "fields" parameter to view specific details')

    @staticmethod
    def validate_fields(fields):
        try:
            return [field.strip() for field in fields.split(',')]
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[fields] is invalid. (parameter.fields)')


class CountCategoriesQueryParamsSerializer(BaseSerializer):
    shop_no = serializers.IntegerField(required=False, help_text="Shop Number")
    category_depth = serializers.IntegerField(
        required=False, help_text='Search for the category that you want to retrieve with its category depth.')
    category_no = serializers.IntegerField(required=False, help_text='Category number of the category you want to read')
    parent_category_no = serializers.IntegerField(required=False, help_text="""Parent Category Number

You can search for the category with its parent category number.
If you want to search for main categories, enter “parent_category_number=1.”""")

    category_name = serializers.CharField(required=False, help_text="""Category name

Search for product categories of which names include the search query that you enter. The search query is 
case-insensitive.""")

    @staticmethod
    def validate_category_depth(category_depth):
        if category_depth not in range(1, 5):
            raise serializers.ValidationError('[category_depth] is invalid. (parameter.category_depth)')

        return category_depth


class CountCategorySerializer(BaseSerializer):
    count = serializers.IntegerField(default=3, help_text="Count of product categories")


class DeleteCategoryNoSerializer(BaseSerializer):
    category_no = serializers.IntegerField(help_text="Deleted product category number")


