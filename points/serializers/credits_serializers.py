import datetime

from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from points.models.credits_models import Emoney
from points.utils.constant import CONSTANT_CREDITS_MILAGE_TYPE_MAPPING, CONSTANT_CREDITS_MILAGE_TYPE_REVERSE_MAPPING
from utils.base_serializer import BaseModelSerializer, BaseSerializer, UnixTimestampField, CustomFloatField


class CreditSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(required=False, default=1, help_text="Shop Number")
    issue_date = UnixTimestampField(source='reg_date', help_text='Registered date')
    group_name = serializers.CharField(  # Not implemented
        required=False, allow_null=True)
    member_id = serializers.CharField(help_text='Member id')

    increase_amount = serializers.SerializerMethodField(required=False)
    decrease_amount = serializers.SerializerMethodField(required=False)
    balance = CustomFloatField(inp_field='balance', default=0, source='member_emoney', help_text='Balance')

    admin_id = serializers.CharField(help_text='Admin ID')
    admin_name = serializers.SerializerMethodField(help_text='Admin name')
    reason = serializers.CharField(
        source='title', required=False, allow_null=True, help_text='Reason for increase / decrease mileage.')

    case = serializers.SerializerMethodField(
        help_text="""cases for issuing credits

A: cancel order
B: refund deposit
C: purchase goods
D: arbitrary adjustment
E: cash refund
G: charge"""
)
    order_id = serializers.CharField(  # Not implemented
        required=False, allow_null=True)

    @extend_schema_field({'type': 'string'})
    def get_increase_amount(self, obj):
        return f"{obj.amount:.2f}" if obj.ctype == '+' else None

    @extend_schema_field({'type': 'string'})
    def get_decrease_amount(self, obj):
        return f"{obj.amount:.2f}" if obj.ctype == '-' else None

    @extend_schema_field({'type': 'string'})
    def get_admin_name(self, obj):
        return self.context['admin_mapping'].get(obj.admin_id, None)

    @extend_schema_field({'type': 'string', 'example': 'P'})
    def get_case(self, obj):
        return CONSTANT_CREDITS_MILAGE_TYPE_MAPPING.get(obj.mtype, 'D')

    def __init__(self, *args, **kwargs):
        fields = kwargs.pop("fields", None)

        if fields:
            for item in dict(self.fields):
                if item not in fields:
                    self.fields.pop(item)

        super().__init__(*args, **kwargs)
        for field in self.fields:  # iterate over the serializer fields
            self.fields[field].error_messages['required'] = f'[mileage {field}] is a required field. (parameter.{field})'
            self.fields[field].error_messages['blank'] = f'[mileage {field}] cannot be blank. (parameter.{field})'
            self.fields[field].error_messages['null'] = f'[mileage {field}] cannot be null. (parameter.{field})'
            self.fields[field].error_messages['invalid'] = f'[mileage {field}] is invalid. (parameter.{field})'

    class Meta:
        model = Emoney
        fields = ["shop_no", "issue_date", "group_name", "member_id", "increase_amount", "decrease_amount", "balance",
                  "admin_id", "admin_name", "reason", "case", "order_id",
                  ]


class CreditQueryParamsSerializer(BaseSerializer):
    shop_no = serializers.IntegerField(default=1, help_text='Shop Number')
    start_date = serializers.DateField(required=True, help_text='Search Start Date', format='%Y-%m-%d')
    end_date = serializers.DateField(required=True, help_text='Search End Date', format='%Y-%m-%d')
    fields = serializers.CharField(required=False, help_text='Use the "fields" parameter to view specific details')
    admin_id = serializers.CharField(required=False, help_text='Admin ID')
    case = serializers.CharField(required=False, help_text='Cases for issuing credits')

    @staticmethod
    def validate_fields(fields):
        try:
            return [field.strip() for field in fields.split(',')]
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[fields] is invalid. (parameter.fields)')

    @staticmethod
    def validate_start_date(start_date):
        try:
            # start_date = datetime.datetime.strptime(start_date, "%Y-%m-%d")
            return datetime.datetime.combine(start_date, datetime.time.min).timestamp()
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError(
                '[start_date] (Y-m-d) is invalid. (parameter.start_date)')

    @staticmethod
    def validate_end_date(end_date):
        try:
            # end_date = datetime.datetime.strptime(end_date, "%Y-%m-%d")
            return datetime.datetime.combine(end_date, datetime.time.max).timestamp()
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[end_date] (Y-m-d) is invalid. (parameter.end_date)')

    @staticmethod
    def validate_admin_id(admin_id):
        if not Emoney.objects.filter(admin_id=admin_id).exists():
            raise serializers.ValidationError(f'[mileage admin_id] {admin_id} is not found. (parameter.admin_id)')

        return admin_id

    @staticmethod
    def validate_case(case):
        valid_case = CONSTANT_CREDITS_MILAGE_TYPE_REVERSE_MAPPING.get(case, None)

        if valid_case is None:
            raise serializers.ValidationError(
                f"[mileage case] {case} is invalid (must be 'A', 'B', 'C', 'E' or 'G'). (parameter.case)")
        return valid_case
