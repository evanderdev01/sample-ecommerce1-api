from django.utils import timezone
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from benefits.models.coupons_models import Coupon
from utils.base_serializer import BaseModelSerializer, BaseSerializer, UnixTimestampField, CustomFloatField


class CouponSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(
        read_only=True, default=1,
        help_text='A unique number assigned to a store using the default store language or other languages')
    coupon_no = serializers.IntegerField(source='no', read_only=True, help_text='Number of coupon')
    coupon_type = serializers.SerializerMethodField(help_text="""Coupon type

O: Online coupon
S: Off-line serial coupon""")
    coupon_name = serializers.CharField(source='name', help_text='Coupon name')

    coupon_description = serializers.CharField(source='explain', help_text='Coupon description')
    created_date = UnixTimestampField(source='reg_date', read_only=True, help_text="Registration date")
    deleted = serializers.SerializerMethodField(help_text='Whether the coupon is deleted')

    is_stopped_issued_coupon = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    pause_begin_datetime = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    pause_end_datetime = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    benefit_text = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    benefit_type = serializers.SerializerMethodField(help_text='Benefit type')
    benefit_price = serializers.SerializerMethodField(help_text='Benefit price')
    benefit_percentage = serializers.SerializerMethodField(help_text='Benefit percentage')

    benefit_percentage_round_unit = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    benefit_percentage_max_price = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    include_regional_shipping_rate = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    include_foreign_delivery = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    coupon_direct_url = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    issue_sub_type = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    issue_member_join = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    issue_member_join_recommend = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    issue_member_join_type = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    issue_order_amount_type = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    issue_order_start_date = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    issue_order_end_date = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    issue_order_amount_limit = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    issue_order_amount_min = serializers.CharField(  # Not implemented
        read_only=True, default=None,
        # required=False, source='buy_prcs', default=0,
        help_text="""Minimum order amount

You may set the minimum amount for the order amount for issuing coupon.""")
    issue_order_amount_max = serializers.CharField(  # Not implemented
        read_only=True, default=None,
        # required=False, source='buy_prce', default=0,
        help_text="""Maximum order amount

You may set the maximum amount for the order amount for issuing coupon.""")
    issue_order_path = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    issue_order_type = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    issue_order_available_product = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    issue_order_available_category = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    issue_anniversary_type = serializers.SerializerMethodField(help_text='Anniversary type')

    issue_module_type = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    issue_review_count = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    issue_review_has_image = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    issue_quantity_min = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    issue_quntity_type = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    issue_max_count = serializers.IntegerField(
        source='release_limit_ea', help_text='Maximum number of coupons that can be issued')

    issue_max_count_by_user = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    issue_count_per_once = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    issued_count = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    issue_member_group_no = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    issue_member_group_name = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    issue_no_purchase_period = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    issue_reserved = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    issue_reserved_date = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    available_date = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    available_period_type = serializers.CharField(source='udate_type', help_text='Available period type')
    available_begin_datetime = serializers.CharField(source='ustart_date', help_text='Available start date')
    available_end_datetime = serializers.CharField(source='ufinish_date', help_text='Available end date')

    available_site = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    available_scope = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    available_day_from_issued = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    available_price_type = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    available_order_price_type = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    available_min_price = CustomFloatField(
        inp_field='available_min_price', source='buy_prcs', help_text='''Available price

Coupon available purchase amount.''')

    available_amount_type = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    available_payment_method = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    available_product = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    available_product_list = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    available_category = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    available_category_list = serializers.SerializerMethodField(help_text='Available category list')

    available_coupon_count_by_order = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    serial_generate_method = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    coupon_image_type = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    coupon_image_path = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    show_product_detail = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    use_notification_when_login = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    send_sms_for_issue = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    send_email_for_issue = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    def __init__(self, *args, **kwargs):
        fields = kwargs.pop("fields", None)

        if fields:
            for item in dict(self.fields):
                if item not in fields:
                    self.fields.pop(item)

        super().__init__(*args, **kwargs)

    @extend_schema_field({'type': 'string', 'example': 'O'})
    def get_coupon_type(self, obj):
        if obj.is_type == "A":
            return 'O'
        elif obj.is_type == "B":
            return "S"
        return None

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_deleted(self, obj):
        stat = self.context['latest_coupon_logs_mapping'].get(obj.no, {})

        return 'T' if stat == '3' else 'F'

    @extend_schema_field({'type': 'string', 'example': 'A'})
    def get_benefit_type(self, obj):
        if obj.sale_type == 'm':
            return 'A'
        elif obj.sale_type == 'p':
            return 'B'
        return None

    @extend_schema_field({'type': 'string', 'example': '1000'})
    def get_benefit_price(self, obj):
        if obj.sale_type == 'm':
            return f"{obj.sale_prc:.2f}"
        return None

    @extend_schema_field({'type': 'string', 'example': '10'})
    def get_benefit_percentage(self, obj):
        if obj.sale_type == 'p':
            return f"{obj.sale_prc:.2f}"
        return None

    @extend_schema_field({'type': 'string', 'example': 'B'})
    def get_issue_anniversary_type(self, obj):
        return "B" if obj.is_birth else None

    @extend_schema_field({'type': 'string', 'example': None})
    def get_available_category_list(self, obj):
        if obj.attachtype == '1':
            return obj.attach_items
        return None

    class Meta:
        model = Coupon
        fields = [
            "shop_no", "coupon_no", "coupon_type", "coupon_name", "coupon_description", "created_date", "deleted",
            "is_stopped_issued_coupon", "pause_begin_datetime", "pause_end_datetime", "benefit_text", "benefit_type",
            "benefit_price", "benefit_percentage", "benefit_percentage_round_unit", "benefit_percentage_max_price",
            "include_regional_shipping_rate", "include_foreign_delivery", "coupon_direct_url", "issue_sub_type",
            "issue_member_join", "issue_member_join_recommend", "issue_member_join_type", "issue_order_amount_type",
            "issue_order_start_date", "issue_order_end_date", "issue_order_amount_limit", "issue_order_amount_min",
            "issue_order_amount_max", "issue_order_path", "issue_order_type", "issue_order_available_product",
            "issue_order_available_category", "issue_anniversary_type", "issue_module_type", "issue_review_count",
            "issue_review_has_image", "issue_quantity_min", "issue_quntity_type", "issue_max_count",
            "issue_max_count_by_user", "issue_count_per_once", "issued_count", "issue_member_group_no",
            "issue_member_group_name", "issue_no_purchase_period", "issue_reserved", "issue_reserved_date",
            "available_date", "available_period_type", "available_begin_datetime", "available_end_datetime",
            "available_site", "available_scope", "available_day_from_issued", "available_price_type",
            "available_order_price_type", "available_min_price", "available_amount_type", "available_payment_method",
            "available_product", "available_product_list", "available_category", "available_category_list",
            "available_coupon_count_by_order", "serial_generate_method", "coupon_image_type", "coupon_image_path",
            "show_product_detail", "use_notification_when_login", "send_sms_for_issue", "send_email_for_issue",
        ]


class CouponListRequestSerializer(BaseSerializer):
    coupon_no = serializers.CharField(
        required=False, help_text='Retrieve a specific coupons with coupon_no parameter')
    coupon_name = serializers.CharField(
        required=False, help_text='Retrieve a specific coupons with coupon_name parameter')
    fields = serializers.CharField(required=False, help_text='Retrieve benefits with fields parameter')

    @staticmethod
    def validate_fields(fields):
        try:
            return [field.strip() for field in fields.split(',')]
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[promotion fields] is invalid. (parameter.fields)')


class CouponDiscountAmountCreateSerializer(BaseSerializer):
    benefit_price = CustomFloatField(
        inp_field='benefit_price', source='sale_prc', default=0.0, help_text="Discount rate")

    @staticmethod
    def validate_benefit_price(benefit_price):
        if not benefit_price.is_integer():
            raise serializers.ValidationError(
                '[discount_amount.benefit_price] must be a whole number in decimal form (e.g., 1.00, 2.00). '
                '(parameter.discount_amount)')

        if benefit_price < 0:
            raise serializers.ValidationError(
                '[discount_amount.benefit_price] must be greater than 0. (parameter.discount_amount)')

        return benefit_price


class CouponCreateSerializer(BaseModelSerializer):
    coupon_name = serializers.CharField(source='name', help_text='Coupon name')
    benefit_type = serializers.CharField(source='sale_type', help_text='Benefit type')
    available_period_type = serializers.CharField(source='udate_type', help_text='Available period type')
    # available_begin_datetime = serializers.DateTimeField(
    #     required=False, source='ustart_date', format="%Y-%m-%dT%H:%M:%S%z")
    # available_end_datetime = serializers.DateTimeField(
    #     required=False, source='ufinish_date', format="%Y-%m-%dT%H:%M:%S%z")
    available_begin_datetime = serializers.CharField(
        source='ustart_date', required=False, help_text='Available start date', max_length=10,
        error_messages={'max_length': '[available_begin_datetime] cannot have more than 10 characters. '
                                      '(parameter.available_begin_datetime)'})
    available_end_datetime = serializers.CharField(
        source='ufinish_date', required=False, help_text='Available end date', max_length=10,
        error_messages={'max_length': '[available_end_datetime] cannot have more than 10 characters. '
                                      '(parameter.available_end_datetime)'})

    available_site = serializers.CharField(read_only=True, default=None)
    available_scope = serializers.CharField(read_only=True, default=None)
    available_product = serializers.CharField(read_only=True, default=None)
    available_category = serializers.CharField(read_only=True, default=None)
    available_amount_type = serializers.CharField(read_only=True, default=None)
    available_coupon_count_by_order = serializers.CharField(read_only=True, default=None)
    discount_amount = CouponDiscountAmountCreateSerializer(required=False, help_text='Discount amount')
    available_min_price = CustomFloatField(
        inp_field='available_min_price', source='buy_prcs', help_text='''Available price

Coupon available purchase amount.''')
    # issue_order_amount_min = serializers.CharField(
    #     read_only=True, default=None,
    #     # required=False, source='buy_prcs', default=0,
    #     help_text="""Minimum order amount
    #
    # You may set the minimum amount for the order amount for issuing coupon.""")
    # issue_order_amount_max = serializers.CharField(
    #     read_only=True, default=None,
    #     # required=False, source='buy_prce', default=0,
    #     help_text="""Maximum order amount
    #
    # You may set the maximum amount for the order amount for issuing coupon.""")

    @staticmethod
    def validate_benefit_type(benefit_type):
        if benefit_type == 'A':
            return 'm'
        elif benefit_type == 'B':
            return 'p'
        else:
            raise serializers.ValidationError('benefit_type must be either "A" or "B"')

    # @staticmethod
    # def validate_available_begin_datetime(available_begin_datetime):
    #     return available_begin_datetime.timestamp()
    #
    # @staticmethod
    # def validate_available_end_datetime(available_end_datetime):
    #     return available_end_datetime.timestamp()

    # @staticmethod
    # def validate_issue_order_amount_min(issue_order_amount_min):
    #     if issue_order_amount_min < 0:
    #         raise serializers.ValidationError('[issue_order_amount_min] must be greater than 0. '
    #                                           '(parameter.issue_order_amount_min)')
    #     return issue_order_amount_min
    #
    # @staticmethod
    # def validate_issue_order_amount_max(issue_order_amount_max):
    #     if issue_order_amount_max < 0:
    #         raise serializers.ValidationError('[issue_order_amount_max] must be greater than 0. '
    #                                           '(parameter.issue_order_amount_max)')
    #     return issue_order_amount_max

    # def validate(self, data):
    #     buy_prcs = data.get('buy_prcs', 0)
    #     buy_prce = data.get('buy_prce', 0)
    #     if buy_prcs and buy_prce and buy_prcs > buy_prce:
    #         raise serializers.ValidationError(
    #             '[issue_order_amount_min] must be less than or equal to [issue_order_amount_max]. '
    #             '(parameter.issue_order_amount_min, parameter.issue_order_amount_max)')
    #
    #     return data

    @staticmethod
    def validate_available_min_price(available_min_price):
        if available_min_price < 0:
            raise serializers.ValidationError('[available_min_price] must be greater than 0. '
                                              '(parameter.available_min_price)')

        if not available_min_price.is_integer():
            raise serializers.ValidationError('[available_min_price] is invalid. '
                                              '(parameter.available_min_price)')

        return available_min_price

    def create(self, validated_data):
        return Coupon.objects.create(
            code='',
            name=validated_data['name'],
            updir='',
            upfile1='',
            stype='1',
            sale_prc=validated_data.get('discount_amount', {}).get('sale_prc', 0),
            prc_limit=0,
            sale_limit=0,
            rdate_type="1",
            udate_type="1",
            rstart_date='',
            rfinish_date='',
            ustart_date=validated_data.get('ustart_date', 0),
            ufinish_date=validated_data.get('ufinish_date', 0),
            sale_type=validated_data.get('sale_type', 'm'),
            reg_date=timezone.now().timestamp(),
            is_type='A',
            auto_cpn='',
            down_hit=2,
            down_type='A',
            down_grade=0,
            down_gradeonly='Y',
            download_limit='2',
            download_limit_ea=0,
            use_limit='',
            release_limit='1',
            release_limit_ea=0,
            auth_code='',
            attachtype=0,
            attach_items='',
            is_birth='N',
            udate_limit=0,
            device='',
            pay_type=1,
            place='',
            explain='',
            partner_type='0',
            partner_no=0,
            partner_fee=0.0,
            weeks='',
            sale_prc_over='',
            cpn_option='',
            down_msg='',
            buy_prcs=validated_data.get('buy_prcs', 0),
            buy_prce=0,
            # buy_prce=validated_data.get('buy_prce', 0),
        )

    class Meta:
        model = Coupon
        fields = ["coupon_name", "benefit_type", "available_period_type", "available_begin_datetime",
                  "available_end_datetime", "available_site", "available_scope", "available_product",
                  "available_category", "available_amount_type", "available_coupon_count_by_order", "discount_amount",
                  "available_min_price"
                  ]


class CouponRequestSerializer(BaseSerializer):
    fields = serializers.CharField(required=False, help_text='Use the "fields" parameter to view specific details')

    @staticmethod
    def validate_fields(fields):
        try:
            return [field.strip() for field in fields.split(',')]
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[fields] is invalid. (parameter.fields)')


class CouponCountRequestSerializer(BaseSerializer):
    coupon_no = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="Coupon name")
