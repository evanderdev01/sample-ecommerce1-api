from django.utils import timezone
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from benefits.models.benefits_models import Event
from utils.base_serializer import BaseModelSerializer, BaseSerializer, CustomBooleanField, UnixTimestampField, \
    CustomFloatField


class PromotionSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(
        read_only=True, default=1,
        help_text='A unique number assigned to a store using the default store language or other languages')
    benefit_no = serializers.IntegerField(source='no', read_only=True, help_text='Number of benefit')
    use_benefit = CustomBooleanField(inpfname='use_benefit', source='event_use', help_text='Whether proceed benefit')
    benefit_name = serializers.CharField(source='event_name', help_text='Name of benefit')
    benefit_division = serializers.SerializerMethodField(help_text="""Type of benefit

Whether the incentive is a discount or a gift""")
    benefit_type = serializers.CharField(read_only=True, default="DP", help_text="Detail type of beneift")
    use_benefit_period = serializers.CharField(read_only=True, default='T', help_text="benefit period setting")
    benefit_start_date = UnixTimestampField(source='event_begin', help_text="""Benefit start date

The date when the incentive becomes valid""")
    benefit_end_date = UnixTimestampField(source='event_finish', help_text="""Benefit end date

The date when the incentive expires""")
    platform_types = serializers.ListField(read_only=True, default=["P", "M"], help_text="coverage of benefit")
    use_group_binding = serializers.SerializerMethodField(help_text="""participation target setting

Customer group for which the incentive is applicable. (Both customers and guests, guests only, customers only)""")
    customer_group_list = serializers.SerializerMethodField(help_text="""Customer tiers

Customer levels eligible for receiving incentives""")
    product_binding_type = serializers.CharField(  # Not implemented
        read_only=True, default='A', help_text="Product range")
    use_except_category = serializers.CharField(  # Not implemented
        read_only=True, default='F', help_text="Exclude product tax benefit")
    icon_url = serializers.CharField(  # Not implemented
        required=False, allow_null=True, help_text="Path")
    available_coupon = serializers.CharField(  # Not implemented
        read_only=True, default='T', help_text="""coverage of coupon

Settings for allowing customers to use multiple coupons at once""")

    created_date = UnixTimestampField(source='reg_date', read_only=True, help_text="Registration date")

    def __init__(self, *args, **kwargs):
        fields = kwargs.pop("fields", None)

        if fields:
            for item in dict(self.fields):
                if item not in fields:
                    self.fields.pop(item)

        super().__init__(*args, **kwargs)

    @extend_schema_field({'type': 'string', 'example': 'P'})
    def get_benefit_division(self, obj):
        if obj.event_type == "1":
            return 'P'
        elif obj.event_type == "2":
            return "D"
        return None

    @extend_schema_field({'type': 'string', 'example': []})
    def get_customer_group_list(self, obj):
        return self.context['customer_group_list']

    @extend_schema_field({'type': 'string', 'example': 'A'})
    def get_use_group_binding(self, obj):
        if obj.event_obj == "1":
            return "A"
        elif obj.event_obj == "2":
            return "M"
        elif obj.event_obj == "3":
            return "C"
        return None

    class Meta:
        model = Event
        fields = ['shop_no', 'benefit_no', 'use_benefit', 'benefit_name', 'benefit_division', 'benefit_type',
                  'use_benefit_period', 'benefit_start_date', 'benefit_end_date', 'platform_types',
                  'use_group_binding', 'customer_group_list', 'product_binding_type', 'use_except_category',
                  'icon_url', 'available_coupon', 'created_date']


class PromotionListRequestSerializer(BaseSerializer):
    benefit_name = serializers.CharField(required=False,
                                         help_text='Retrieve a specific benefits with benefit_name parameter')
    platform_type = serializers.CharField(required=False, allow_blank=True, allow_null=True,
                                          help_text='Retrieve multiple benefits')
    fields = serializers.CharField(required=False, help_text='Retrieve benefits with fields parameter')

    @staticmethod
    def validate_fields(fields):
        try:
            return [field.strip() for field in fields.split(',')]
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[promotion fields] is invalid. (parameter.fields)')


class PromotionCustomerSerializer(PromotionSerializer):
    period_sale = serializers.SerializerMethodField(help_text="Limited time discount settings")

    repurchase_sale = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    bulk_purchase_sale = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    member_sale = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    new_product_sale = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    shipping_fee_sale = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    gift = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    gift_product_bundle = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    @extend_schema_field({'type': 'object', 'example': None})
    def get_period_sale(self, obj):
        discount_truncation_unit = None
        if obj.event_round == '10':
            discount_truncation_unit = 'T'
        elif obj.event_round == '100':
            discount_truncation_unit = 'M'
        elif obj.event_round == '1000':
            discount_truncation_unit = 'H'
        elif obj.event_round == '1':
            discount_truncation_unit = 'O'

        return {
            "product_list": None,
            "add_category_list": None,
            "except_category_list": None,
            "discount_purchasing_quantity": 'F',
            "discount_value": f"{obj.event_per:.2f}" if obj.event_per else '0.00',
            "discount_value_unit": "P",
            "discount_truncation_unit": discount_truncation_unit,
            "discount_truncation_method": "C"
        }

    class Meta(PromotionSerializer.Meta):
        fields = PromotionSerializer.Meta.fields + [
            'period_sale', 'repurchase_sale', 'bulk_purchase_sale', 'member_sale', 'new_product_sale',
            'shipping_fee_sale', 'gift', 'gift_product_bundle']


class PromotionPeriodSaleCreateUpdateSerializer(BaseSerializer):
    discount_value = CustomFloatField(
        inp_field='discount_value', source='event_per', default=0, help_text="Discount rate")
    discount_truncation_unit = serializers.CharField(
        required=False, source='event_round', default="T", help_text="Discount rounding unit")

    @staticmethod
    def validate_discount_value(discount_value):
        if discount_value > 100:
            raise serializers.ValidationError('[discount_value] cannot be greater than 100. (parameter.discount_value)')

        return discount_value

    @staticmethod
    def validate_discount_truncation_unit(discount_truncation_unit):
        if discount_truncation_unit == "T":
            return "10"
        elif discount_truncation_unit == "M":
            return "100"
        elif discount_truncation_unit == "H":
            return "1000"
        # elif discount_truncation_unit == "O":
        #     return "1"
        else:
            raise serializers.ValidationError('[discount_truncation_unit] is invalid. '
                                              '(parameter.discount_truncation_unit)')


class PromotionCreateUpdateSerializer(PromotionCustomerSerializer):
    benefit_start_date = serializers.DateTimeField(source='event_begin', format="%Y-%m-%dT%H:%M:%S%z")
    benefit_end_date = serializers.DateTimeField(source='event_finish', format="%Y-%m-%dT%H:%M:%S%z")

    use_group_binding = serializers.CharField(
        required=False, source='event_obj', default="A", help_text="participation target setting")
    benefit_division = serializers.CharField(source='event_type', help_text="Type of benefit")
    discount_value = CustomFloatField(
        inp_field='discount_value', source='event_per', default=0, help_text="Discount rate")
    discount_truncation_unit = serializers.CharField(
        required=False, source='event_round', default="T", help_text="Discount rounding unit")

    @staticmethod
    def validate_discount_value(discount_value):
        if discount_value > 100:
            raise serializers.ValidationError('[discount_value] cannot be greater than 100. (parameter.discount_value)')

        return discount_value

    @staticmethod
    def validate_discount_truncation_unit(discount_truncation_unit):
        if discount_truncation_unit == "T":
            return "10"
        elif discount_truncation_unit == "M":
            return "100"
        elif discount_truncation_unit == "H":
            return "1000"
        # elif discount_truncation_unit == "O":
        #     return "1"
        else:
            raise serializers.ValidationError('[discount_truncation_unit] is invalid. '
                                              '(parameter.discount_truncation_unit)')

    period_sale = PromotionPeriodSaleCreateUpdateSerializer(required=False, help_text="Limited time discount settings")

    @staticmethod
    def validate_benefit_start_date(benefit_start_date):
        return benefit_start_date.timestamp()

    @staticmethod
    def validate_benefit_end_date(benefit_end_date):
        return benefit_end_date.timestamp()

    def validate(self, data):

        if self.instance:
            self.validate_update(data)

        else:
            self.validate_create(data)

        return data

    @staticmethod
    def validate_create(data):
        event_begin = data.get('event_begin')
        event_finish = data.get('event_finish')

        if event_begin >= event_finish:
            raise serializers.ValidationError(
                {'start_date': '[benefit_start_date] should be less than [benefit_end_date]. '
                               '(parameter.benefit_start_date, parameter.benefit_end_date)'})

        return data

    @staticmethod
    def validate_update(data):
        event_begin = data.get('event_begin')
        event_finish = data.get('event_finish')

        if event_begin and not event_finish:
            raise serializers.ValidationError(
                {'benefit_end_date': '[benefit_end_date] is required when input [benefit_start_date]. '
                                     '(parameter.benefit_end_date)'})

        if event_finish and not event_begin:
            raise serializers.ValidationError(
                {'benefit_end_date': '[benefit_start_date] is required when input [benefit_end_date]. '
                                     '(parameter.benefit_start_date)'})

        if event_begin and event_finish and event_begin >= event_finish:
            raise serializers.ValidationError(
                {'start_date': '[benefit_start_date] should be less than benefit_end_date. '
                               '(parameter.benefit_start_date, parameter.benefit_end_date)'})

        return data

    @staticmethod
    def validate_use_group_binding(use_group_binding):
        if use_group_binding == "A":
            return "1"
        elif use_group_binding == "M":
            return "2"
        elif use_group_binding == "C":
            return "3"
        else:
            raise serializers.ValidationError('[use_group_binding] is invalid. (parameter.use_group_binding)')

    @staticmethod
    def validate_benefit_division(benefit_division):
        if benefit_division == "P":
            return "1"
        elif benefit_division == "D":
            return "2"
        else:
            raise serializers.ValidationError('[benefit_division] is invalid. (parameter.benefit_division)')

    def create(self, validated_data):
        return Event.objects.create(
            event_name=validated_data.get('event_name'),
            event_begin=validated_data.get('event_begin'),
            event_finish=validated_data.get('event_finish'),
            event_use=validated_data.get('event_use'),
            event_min_pay=0,
            event_obj=validated_data.get('event_obj'),
            event_type=validated_data.get('event_type'),
            event_milage_addable='N',
            event_milage_addable2=0,
            event_ptype='0',
            event_per=validated_data.get('period_sale', {}).get('event_per', 0),
            event_round=validated_data.get('period_sale', {}).get('event_round', '10'),
            reg_date=timezone.now().timestamp(),
        )

    def update(self, instance, validated_data):
        instance.event_name = validated_data.get('event_name', instance.event_name)
        instance.event_begin = validated_data.get('event_begin', instance.event_begin)
        instance.event_finish = validated_data.get('event_finish', instance.event_finish)
        instance.event_use = validated_data.get('event_use', instance.event_use)
        instance.event_obj = validated_data.get('event_obj', instance.event_obj)
        instance.event_type = validated_data.get('event_type', instance.event_type)

        if 'event_per' in validated_data:
            instance.event_per = validated_data['event_per']
        else:
            instance.event_per = validated_data.get('period_sale', {}).get('event_per', instance.event_per)

        if 'event_round' in validated_data:
            instance.event_round = validated_data['event_round']
        else:
            instance.event_round = validated_data.get('period_sale', {}).get('event_round', instance.event_round)
        instance.save()
        return instance

    class Meta:
        model = Event
        fields = ['shop_no', 'benefit_no', 'use_benefit', 'benefit_name', 'benefit_division', 'discount_value',
                  'discount_truncation_unit', 'benefit_type', 'use_benefit_period', 'benefit_start_date',
                  'benefit_end_date', 'platform_types', 'use_group_binding', 'customer_group_list',
                  'product_binding_type', 'use_except_category', 'icon_url', 'available_coupon', 'created_date',
                  'period_sale', 'repurchase_sale', 'bulk_purchase_sale', 'member_sale', 'new_product_sale',
                  'shipping_fee_sale', 'gift', 'gift_product_bundle'
                  ]


class PromotionRequestSerializer(BaseSerializer):
    fields = serializers.CharField(required=False, help_text='Use the "fields" parameter to view specific details')

    @staticmethod
    def validate_fields(fields):
        try:
            return [field.strip() for field in fields.split(',')]
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[fields] is invalid. (parameter.fields)')


class PromotionCountRequestSerializer(BaseSerializer):
    benefit_name = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="name of benefit")
    benefit_type = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="detail type of benefit")
    period_type = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="type of benefit period")
    benefit_start_date = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="Search Start Date")
    benefit_end_date = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="Search End Date")
    platform_types = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="""coverage of benefit

You can search multiple item with ,(comma)

P : PC shopping mall
M : Mobile shopping mall
A : Plus app""")


class PromotionDeleteSerializer(BaseSerializer):
    shop_no = serializers.IntegerField(
        required=False, default=1, help_text="Shop number")
    benefit_no = serializers.IntegerField(help_text="Number of benefit")
