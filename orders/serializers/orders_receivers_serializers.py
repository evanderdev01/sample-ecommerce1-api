from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from orders.models.orders_models import Order, OrderProduct
from utils.base_serializer import BaseModelSerializer
from collections import defaultdict


class OrderReceiversSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(default=1, read_only=True, help_text='Shop number')
    name = serializers.CharField(source='r_name', help_text="""Receiver name
    Name of recipient. May differ from orderer name or billing name.""")

    names_furigana = serializers.CharField(
        read_only=True, default='', allow_blank=True, help_text="""Receiver name (Pronunciation)

Name of recipient in Japanese Furigana.""")

    phone = serializers.CharField(
        source='r_phone', allow_blank=True, help_text='Office phone number')
    cellphone = serializers.CharField(
        source='r_cell', allow_blank=True, help_text='Receiver mobile phone number')
    virtual_phone_no = serializers.CharField(read_only=True, default=None, help_text='Receiver virtual number')

    zipcode = serializers.CharField(
        source='r_zip', allow_blank=True, help_text='Zipcode')
    address1 = serializers.CharField(
        source='r_addr1', allow_blank=True, help_text='Address1')

    address2 = serializers.CharField(
        source='r_addr2', allow_blank=True, help_text='Address2')

    address_state = serializers.CharField(read_only=True, default=None, help_text='State')
    address_city = serializers.CharField(read_only=True, default=None, help_text='City/Town')
    address_street = serializers.CharField(read_only=True, default=None, help_text='Street')
    address_full = serializers.SerializerMethodField(help_text='Full address')

    name_en = serializers.CharField(read_only=True, default=None, help_text='Receiver name (English)')
    city_en = serializers.CharField(read_only=True, default=None, help_text='Receiver city (English)')
    state_en = serializers.CharField(read_only=True, default=None, help_text='Receiver state (English)')
    country_code = serializers.SerializerMethodField()
    country_name = serializers.SerializerMethodField()
    country_name_en = serializers.SerializerMethodField()
    shipping_message = serializers.SerializerMethodField(help_text='Shipping message')
    clearance_information_type = serializers.CharField(
        read_only=True, default=None, help_text="""customs clearance information

I: ID
P: Passport number
C: Personal Customs Clearance Code""")
    clearance_information = serializers.CharField(
        read_only=True, default=None, help_text='Customs clearance information')

    wish_delivery_date = serializers.CharField(read_only=True, default=None, help_text='Wish delivery date')
    wish_delivery_time = serializers.CharField(read_only=True, default=None, help_text='Wish delivery time')
    shipping_code = serializers.SerializerMethodField(help_text='Shipping code')

    @extend_schema_field({'type': "string"})
    def get_address_full(self, obj):
        address1 = obj.r_addr1 if obj.r_addr1 else ""
        address2 = obj.r_addr2 if obj.r_addr2 else ""
        return f"{address1} {address2}"
    
    def get_shipping_code(self, obj):
        order_products = OrderProduct.objects.filter(ono=obj.ono).order_by('no')

        # Group the order products by dlv_code
        dlv_code_groups = defaultdict(list)
        for product in order_products:
            dlv_code_groups[product.dlv_code].append(product)

        # Find the index of the current product's dlv_code group
        dlv_code_list = list(dlv_code_groups.keys())
        dlv_code_index = dlv_code_list.index(obj.dlv_code)

        return f"D-{obj.ono}-{dlv_code_index:02d}"

    def get_shipping_message(self, obj):
        return Order.objects.get(ono=obj.ono).dlv_memo

    def get_country_code(self, obj):
        order = Order.objects.get(ono=obj.ono)
        if order.delivery_com is None:
            return 'KR'
        return None
    
    def get_country_name(self, obj):
        order = Order.objects.get(ono=obj.ono)
        if order.delivery_com is None:
            return '대한민국'
        return None
    
    def get_country_name_en(self, obj):
        order = Order.objects.get(ono=obj.ono)
        if order.delivery_com is None:            
            return 'Korea'
        return None

    # def update(self, instance, validated_data):
    #     instance.addressee_name = validated_data.get('r_name', instance.r_name)
    #     instance.addressee_phone = validated_data.get('r_phone', instance.r_phone)
    #     instance.addressee_cell = validated_data.get('r_cell', instance.r_cell)
    #     instance.addressee_zip = validated_data.get('r_zip', instance.r_zip)
    #     instance.addressee_addr1 = validated_data.get('r_addr1', instance.r_addr1)
    #     instance.addressee_addr2 = validated_data.get('r_addr2', instance.r_addr2)
    #     instance.dlv_code = validated_data.get('dlv_code', instance.dlv_code)
    #     instance.save()
    #     return instance
    

    class Meta:
        model = OrderProduct
        fields = ["shop_no", "name", "names_furigana", "phone", "cellphone", "virtual_phone_no", "zipcode",
                  "address1", "address2", "address_state", "address_city", "address_street", "address_full",
                  "name_en", "city_en", "state_en", "country_code", "country_name", "country_name_en",
                  "shipping_message", "clearance_information_type", "clearance_information", "wish_delivery_date",
                  "wish_delivery_time", "shipping_code",]


class OrderReceiversUpdateSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(default=1, read_only=True, help_text='Shop number')
    name = serializers.CharField(
        source='r_name', max_length=20, help_text='Receiver name',
        error_messages={
            'max_length': '[name] cannot have more than 20 characters. (parameter.name)'})
    phone = serializers.CharField(
        source='r_phone', max_length=20, allow_blank=True, help_text='Office phone number',
        error_messages={
            'max_length': '[phone] cannot have more than 20 characters. (parameter.phone)'})
    cellphone = serializers.CharField(
        source='r_cell', max_length=20, allow_blank=True, help_text='Receiver mobile phone number',
        error_messages={
            'max_length': '[cellphone] cannot have more than 20 characters. (parameter.cellphone)'})
    shipping_message = serializers.CharField(
        source='dlv_memo', required=False, allow_null=True, allow_blank=True, help_text='Shipping message')
    zipcode = serializers.CharField(
        source='r_zip', min_length=3, max_length=14, allow_blank=True, help_text='Zipcode',
        error_messages={
            'max_length': '[zipcode] cannot have more than 14 characters. (parameter.address1)',
            'min_length': '[zipcode] cannot have less than 3 characters. (parameter.address1)'},)

    address1 = serializers.CharField(
        source='r_addr1', max_length=255, allow_blank=True, help_text='Address1',
        error_messages={'max_length': '[address1] cannot have more than 255 characters. '
                                      '(parameter.address1)'},)
    address2 = serializers.CharField(
        source='r_addr2', max_length=255, allow_blank=True, help_text='Address2',
        error_messages={'max_length': '[address2] cannot have more than 255 characters. (parameter.address2)'},)
    # shipping_code = serializers.CharField(help_text='Shipping code')
    virtual_phone_no = serializers.CharField(source='r_virtual_no', required=False, allow_blank=True, allow_null=True, help_text='Receiver virtual number')
    name_furigana = serializers.CharField(read_only=True, default='', allow_blank=True, help_text='Receiver name (Pronunciation)')
    address_state = serializers.CharField(read_only=True, default=None, help_text='State')
    address_city = serializers.CharField(read_only=True, default=None, help_text='City/Town')
    address_street = serializers.CharField(read_only=True, default=None, help_text='Street')
    address_full = serializers.SerializerMethodField(help_text='Full address')
    name_en = serializers.CharField(read_only=True, default=None, help_text='Receiver name (English)')
    city_en = serializers.CharField(read_only=True, default=None, help_text='Receiver city (English)')
    state_en = serializers.CharField(read_only=True, default=None, help_text='Receiver state (English)')
    street_en = serializers.CharField(read_only=True, default=None, help_text='Receiver street (English)')
    country_code = serializers.SerializerMethodField()
    country_name = serializers.SerializerMethodField()
    country_name_en = serializers.SerializerMethodField()
    clearance_information_type = serializers.CharField(read_only=True, default=None, help_text='Customs clearance information')
    clearance_information = serializers.CharField(read_only=True, default=None, help_text='Customs clearance information')
    change_default_shipping_address = serializers.CharField(read_only=True, default=None, help_text='Change default shipping address')
    wished_delivery_date = serializers.CharField(read_only=True, default=None, help_text='Wished delivery date')
    use_fast_delivery_date = serializers.CharField(read_only=True, default=None, help_text='Use fast delivery date')
    wished_delivery_time = serializers.SerializerMethodField()
    use_fast_delivery_time = serializers.CharField(read_only=True, default=None, help_text='Use fast delivery time')
    shipping_code = serializers.CharField(help_text='Shipping code', required=False, allow_blank=True, allow_null=True)

    def get_address_full(self, obj):
        address1 = obj.r_addr1 if obj.r_addr1 else ""
        address2 = obj.r_addr2 if obj.r_addr2 else ""
        return f"{address1} {address2}"
    
    def get_wished_delivery_time(self, obj):
        return {
            "start_hour": None,
            "end_hour": None
        }

    def get_country_code(self, obj):
        order = Order.objects.get(ono=obj.ono)
        if order.delivery_com is None:
            return 'KR'
        return None
    
    def get_country_name(self, obj):
        order = Order.objects.get(ono=obj.ono)
        if order.delivery_com is None:
            return '대한민국'
        return None
    
    def get_country_name_en(self, obj):
        order = Order.objects.get(ono=obj.ono)
        if order.delivery_com is None:            
            return 'Korea'
        return None
    
    def update(self, instance, validated_data):
        instance.r_name = validated_data.get('r_name', instance.r_name)
        instance.r_phone = validated_data.get('r_phone', instance.r_phone)
        instance.r_cell = validated_data.get('r_cell', instance.r_cell)
        instance.r_zip = validated_data.get('r_zip', instance.r_zip)
        instance.r_addr1 = validated_data.get('r_addr1', instance.r_addr1)
        instance.r_addr2 = validated_data.get('r_addr2', instance.r_addr2)
        instance.addr_changed = 'Y'
        # instance.dlv_code = validated_data.get('dlv_code', instance.dlv_code)
        # instance.r_virtual_no = validated_data.get('r_virtual_no', instance.r_virtual_no)
        instance.save()

        try:
            order = Order.objects.get(ono=instance.ono)
            order.addressee_name = instance.r_name
            order.addressee_phone = instance.r_phone
            order.addressee_cell = instance.r_cell
            order.addressee_zip = instance.r_zip
            order.addressee_addr1 = instance.r_addr1
            order.addressee_addr2 = instance.r_addr2
            order.dlv_memo = validated_data.get('dlv_memo', order.dlv_memo)
            order.save()
        except Order.DoesNotExist:
            pass

        return instance

    class Meta:
        model = OrderProduct
        fields = ["shop_no", "name", "name_furigana", "phone", "cellphone", "virtual_phone_no", "zipcode", "address1", "address2",
                  "address_state", "address_city", "address_street", "address_full", "name_en", "city_en", "state_en",
                  "street_en", "country_code", "country_name", "country_name_en", "shipping_message", "shipping_code",
                  "clearance_information_type", "clearance_information", "change_default_shipping_address",
                  "wished_delivery_date", "use_fast_delivery_date", "wished_delivery_time", "use_fast_delivery_time"]
