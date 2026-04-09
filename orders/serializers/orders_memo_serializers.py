from django.db.models import F
from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from orders.models.orders_memos_models import OrderMemo
from orders.models.orders_models import OrderProduct
from orders.utils.constant import CONST_BASE_TOPIC_TYPE_REVERSE
from users.models import Manager
from utils.base_serializer import BaseModelSerializer, CustomBooleanField, UnixTimestampField, BaseSerializer


@extend_schema_field(OpenApiTypes.STR)
class CustomStarredBooleanField(serializers.Field):
    def to_representation(self, value):
        return "T" if value == "2" else "F"

    def to_internal_value(self, data):
        if data not in ("T", "F"):
            raise serializers.ValidationError(f'[{self.inpfname}] is invalid. (parameter.{self.inpfname})')
        return "2" if data == "T" else "1"

    def __init__(self, *args, inpfname=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.inpfname = inpfname
        self.error_messages = {
            'required': f'[{self.inpfname}] is a required field. (parameter.{self.inpfname})',
            'null': f'[{self.inpfname}] cannot be null. (parameter.{self.inpfname})',
            'blank': f'[{self.inpfname}] cannot be blank. (parameter.{self.inpfname})',
            'invalid': f'[{self.inpfname}] is invalid. (parameter.{self.inpfname})'
        }


class OrderMemoListQueryParamsSerializer(BaseSerializer):
    fields = serializers.CharField(required=False, help_text='Retrieve memos with fields parameter.')

    @staticmethod
    def validate_fields(fields):
        try:
            return [field.strip() for field in fields.split(',')]
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[fields] is invalid. (parameter.fields)')


class OrderMemoListAdminQueryParamsSerializer(BaseSerializer):
    fields = serializers.CharField(required=False, help_text='Retrieve memos with fields parameter.')
    order_id = serializers.CharField(required=False, help_text='Order number')

    @staticmethod
    def validate_fields(fields):
        try:
            return [field.strip() for field in fields.split(',')]
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[fields] is invalid. (parameter.fields)')

    @staticmethod
    def validate_order_id(order_id):
        try:
            return [ono.strip() for ono in order_id.split(',')]
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError(
                '[order_id] is invalid. (parameter.order_id)')


class OrderMemoSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(default=1, read_only=True, required=False, help_text='Shop number')
    memo_no = serializers.IntegerField(source='no', read_only=True, help_text='Order memo number')
    # admin_no = serializers.IntegerField(read_only=True, help_text='Admin number')
    author_id = serializers.CharField(source='admin_id', required=False, max_length=50, help_text='Author ID')
    order_id = serializers.CharField(source='ono', read_only=True, max_length=30, help_text='Order number')
    content = serializers.CharField(help_text='Memo content')
    topic_type = serializers.SerializerMethodField(help_text='Memo type')
    starred_memo = CustomStarredBooleanField(
        inpfname='starred_memo', source='importance', help_text='Whether note importance')
    fixed = CustomBooleanField(
        inpfname='fixed', required=False, allow_null=True, default='N', help_text='Whether note is fixed')

    ip = serializers.CharField(  # not implemented
        read_only=True, default=None)
    use_customer_inquiry = serializers.CharField(  # not implemented
        read_only=True, default=None)
    attach_type = serializers.CharField(  # not implemented
        read_only=True, default=None)

    created_date = UnixTimestampField(source='reg_date', read_only=True, help_text='Registration date')
    # partner_no = serializers.IntegerField(default=0, required=False, help_text='Partner number')
    product_list = serializers.SerializerMethodField(help_text='Product list')

    # @staticmethod
    # def validate_importance(importance):
    #     if importance not in ('1', '2'):
    #         raise serializers.ValidationError('[importance] is invalid. (parameter.importance)')
    #     return importance

    @extend_schema_field({'type': 'string', 'format': 'binary', 'example': []})
    def get_product_list(self, obj):
        products = OrderProduct.objects.only('pno').filter(ono=obj.ono).annotate(
            product_no=F('pno'), product_option=F('option')
        ).values('product_no', 'product_option')

        for product in products:
            product_option = product['product_option'] if product['product_option'] else ''

            product['product_option'] = product_option.replace(
                "<split_small>", " ").replace("<split_big>", " ")

        return list(products)

    def __init__(self, *args, **kwargs):
        fields = kwargs.pop("fields", None)

        if fields:
            for item in dict(self.fields):
                if item not in fields:
                    self.fields.pop(item)

        super().__init__(*args, **kwargs)

    @extend_schema_field({'type': 'string', 'format': 'string', 'example': ''})
    def get_topic_type(self, obj):
        return CONST_BASE_TOPIC_TYPE_REVERSE.get(obj.type, 'cs_05')

    class Meta:
        model = OrderMemo
        fields = ['shop_no', 'memo_no', 'author_id', 'order_id', 'content', 'topic_type', 'starred_memo', 'fixed',
                  'ip', 'use_customer_inquiry', 'attach_type', 'created_date', 'product_list']


class OrderMemoCreateUpdateSerializer(OrderMemoSerializer):
    ip = None
    use_customer_inquiry = None
    attach_type = None
    status = serializers.CharField(read_only=True, default=None, help_text='Status')
    product_list = serializers.ListField(required=False, help_text='Product list')

    def validate(self, data):
        product_list = data.get('product_list', [])

        if product_list:
            raise serializers.ValidationError('Product list is not allowed to modify, set default to []. '
                                              '(parameter.product_list)')

        try:
            admin_id = data.get('admin_id', 'admin')
            if not Manager.objects.filter(admin_id=admin_id).exists():
                raise serializers.ValidationError('[author_id] is not found. (parameter.author_id)')
            data['admin_no'] = Manager.objects.get(admin_id=admin_id).no
        except ValueError:
            raise serializers.ValidationError('[author_id] is invalid. (parameter.author_id)')
        return data

    def to_representation(self, instance):
        ret = super().to_representation(instance)
        products = OrderProduct.objects.only('pno').filter(ono=instance.ono).annotate(
            product_no=F('pno'), product_option=F('option')
        ).values('product_no', 'product_option')

        for product in products:
            product_option = product['product_option'] if product['product_option'] else ''

            product['product_option'] = product_option.replace(
                "<split_small>", " ").replace("<split_big>", " ")

        ret['product_list'] = list(products)

        return ret

    def create(self, validated_data):
        return OrderMemo.objects.create(
            admin_id=validated_data.get('admin_id', 'admin'),
            content=validated_data.get('content', ''),
            importance=validated_data.get('importance', '1'),
            admin_no=validated_data.get('admin_no', 0),
            ono=validated_data.get('ono'),
            partner_no=0,
            type="1",
            reg_date=timezone.now().timestamp())

    def update(self, instance, validated_data):
        # instance.admin_no = validated_data.get('admin_no', instance.admin_no)
        # instance.admin_id = validated_data.get('admin_id', instance.admin_id)
        instance.content = validated_data.get('content', instance.content)
        instance.importance = validated_data.get('importance', instance.importance)
        instance.save()
        return instance

    class Meta:
        model = OrderMemo
        fields = ['shop_no', 'memo_no', 'author_id', 'order_id', 'content', 'topic_type', 'starred_memo', 'fixed',
                  'created_date', 'status', 'product_list']
