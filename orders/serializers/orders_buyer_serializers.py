from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from orders.models.orders_models import Order
from utils.base_serializer import BaseModelSerializer


class OrderBuyerSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(default=1, read_only=True, help_text='Shop number')
    member_id = serializers.CharField(read_only=True, help_text='Member ID')
    member_group_no = serializers.CharField(  # not implemented
        read_only=True, default=None, allow_blank=True, allow_null=True, help_text='Member group number')
    name = serializers.CharField(source='buyer_name', help_text='Buyer name')
    names_furigana = serializers.CharField(  # not implemented
        read_only=True, default=None, allow_blank=True, help_text='orderer name in Japanese Furigana')
    email = serializers.CharField(
        source='buyer_email', allow_blank=True, help_text='Buyer email address')
    phone = serializers.CharField(
        source='buyer_phone', allow_blank=True, help_text='Buyer phone number')
    cellphone = serializers.CharField(
        source='buyer_cell', allow_blank=True, help_text='Buyer mobile number')
    customer_notification = serializers.CharField(  # not implemented
        required=False, allow_null=True, default=None, help_text='Customer notification')

    updated_date = serializers.CharField(  # not implemented
        read_only=True, default=None, help_text='Updated date')
    user_id = serializers.SerializerMethodField(help_text='User ID')
    user_name = serializers.SerializerMethodField(help_text='Username')
    company_name = serializers.CharField(  # not implemented
        read_only=True, default=None, help_text='Company name')
    company_registration_no = serializers.CharField(  # not implemented
        read_only=True, default=None, help_text='Company registration number')
    buyer_zipcode = serializers.CharField(
        source='buyer_zip', min_length=3, max_length=14, allow_blank=True, help_text='Buyer zip code',
        error_messages={
            'max_length': '[buyer_zipcode] cannot have more than 14 characters. (parameter.buyer_zipcode)',
            'min_length': '[buyer_zipcode] cannot have less than 3 characters. (parameter.buyer_zipcode)'},
    )
    buyer_address1 = serializers.CharField(
        source='buyer_addr1', max_length=255, allow_blank=True, help_text='Buyer address1',
        error_messages={'max_length': '[buyer_address1] cannot have more than 255 characters. '
                                      '(parameter.buyer_address1)'}, )

    buyer_address2 = serializers.CharField(
        source='buyer_addr2', max_length=255, allow_blank=True, help_text='Buyer address2',
        error_messages={'max_length': '[buyer_address2] cannot have more than 255 characters. '
                                      '(parameter.buyer_address2)'},)

    @extend_schema_field({'type': 'integer', 'example': 1})
    def get_user_id(self, obj):
        return self.context['order_log']['admin_no']

    @extend_schema_field({'type': 'string', 'example': 'admin'})
    def get_user_name(self, obj):
        return self.context['order_log']['admin_id']

    @staticmethod
    def validate_customer_notification(customer_notification):
        if customer_notification is not None:
            raise serializers.ValidationError('[customer_notification] cannot be updated, set default to null')

        return customer_notification

    def update(self, instance, validated_data):
        instance.buyer_name = validated_data.get('buyer_name', instance.buyer_name)
        instance.buyer_email = validated_data.get('buyer_email', instance.buyer_email)
        instance.buyer_phone = validated_data.get('buyer_phone', instance.buyer_phone)
        instance.buyer_cell = validated_data.get('buyer_cell', instance.buyer_cell)
        instance.buyer_zip = validated_data.get('buyer_zip', instance.buyer_zip)
        instance.buyer_addr1 = validated_data.get('buyer_addr1', instance.buyer_addr1)
        instance.buyer_addr2 = validated_data.get('buyer_addr2', instance.buyer_addr2)
        instance.save()
        return instance

    def __init__(self, *args, **kwargs):
        fields = kwargs.pop("fields", None)

        if fields:
            for item in dict(self.fields):
                if item not in fields:
                    self.fields.pop(item)

        super().__init__(*args, **kwargs)

    class Meta:
        model = Order
        fields = ["shop_no", "member_id", "member_group_no", "name", "names_furigana", "email", "phone", "cellphone",
                  "customer_notification", "updated_date", "user_id", "user_name", "company_name",
                  "company_registration_no", "buyer_zipcode", "buyer_address1", "buyer_address2",]
