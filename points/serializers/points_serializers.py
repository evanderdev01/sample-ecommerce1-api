import datetime

from django.db import transaction
from django.utils import timezone
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from customers.models import Member
from points.models.points_models import Milage
from points.utils.constant import CONSTANT_POINTS_MILAGE_TYPE_MAPPING
from utils.base_serializer import BaseModelSerializer, BaseSerializer, CustomFloatField, UnixTimestampField


class MilageSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(required=False, default=1, help_text="Shop Number")
    case = serializers.SerializerMethodField(
        help_text="""mileage type

If you request all without specifying a loyalty point type, 'D: Refund to points' is excluded in response, hence you \n
need to specify the type to retrieve a certain type of refund."""
    )
    member_id = serializers.CharField(help_text='Member id')
    group_name = serializers.CharField(  # Not implemented
        required=False, allow_null=True)
    available_points_increase = serializers.SerializerMethodField(required=False)
    available_points_decrease = serializers.SerializerMethodField(required=False)
    available_points_total = serializers.CharField(required=False, allow_null=True)
    unavailable_points = serializers.CharField(  # Not implemented
        required=False, allow_null=True)
    order_date = serializers.CharField(  # Not implemented
        required=False, allow_null=True)
    issue_date = UnixTimestampField(source='reg_date', help_text='Registered date')
    available_date = serializers.CharField(  # Not implemented
        required=False, allow_null=True)
    admin_id = serializers.CharField(help_text='Admin ID')
    admin_name = serializers.CharField(  # Not implemented
        required=False, allow_null=True)
    order_id = serializers.CharField(  # Not implemented
        required=False, allow_null=True)
    reason = serializers.CharField(
        source='title', required=False, allow_null=True, help_text='Reason for increase / decrease mileage.')

    @extend_schema_field({'type': 'string'})
    def get_available_points_increase(self, obj):
        return f"{obj.amount:.2f}" if obj.ctype == '+' else None

    @extend_schema_field({'type': 'string'})
    def get_available_points_decrease(self, obj):
        return f"{obj.amount:.2f}" if obj.ctype == '-' else None

    @extend_schema_field({'type': 'string', 'example': 'P'})
    def get_case(self, obj):
        return CONSTANT_POINTS_MILAGE_TYPE_MAPPING.get(obj.mtype, 'P')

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
        model = Milage
        fields = ['shop_no', 'case', 'member_id', 'group_name', 'available_points_increase',
                  'available_points_decrease', 'available_points_total', 'unavailable_points',
                  'order_date', 'issue_date', 'available_date', 'admin_id', 'admin_name', 'order_id', 'reason']


class MilageQueryParamsSerializer(BaseSerializer):
    shop_no = serializers.IntegerField(default=1, help_text='Shop Number')
    start_date = serializers.DateField(required=True, help_text='Search Start Date', format='%Y-%m-%d')
    end_date = serializers.DateField(required=True, help_text='Search End Date', format='%Y-%m-%d')
    fields = serializers.CharField(required=False, help_text='Use the "fields" parameter to view specific details')
    member_id = serializers.CharField(required=False, help_text='Member id')

    @staticmethod
    def validate_member_id(member_id):
        if not Milage.objects.filter(member_id=member_id).exists():
            raise serializers.ValidationError(f'[mileage member_id] {member_id} is not found. (parameter.member_id)')

        return member_id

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


class MilageCreateSerializer(BaseSerializer):
    shop_no = serializers.IntegerField(default=1, help_text='Shop Number')
    member_id = serializers.CharField(help_text='Member id')
    order_id = serializers.CharField(required=False, help_text='Order id')
    amount = CustomFloatField(inp_field='amount', help_text="""mileage amount

Maximum 1,000,000 mileage can be given for a single request.
Cannot deduct more than available mileage.""")
    type = serializers.CharField(source="ctype", help_text="""whether increase/decrease mileage

You can choose whether increase or decrease mileage.

increase : add mileage
decrease : deduct mileage""")
    reason = serializers.CharField(required=False, allow_blank=True, source='title',
                                   help_text="""reason for provide mileage

Reason for increase / decrease mileage.""")

    def validate(self, data):
        if data['ctype'] not in ('increase', 'decrease'):
            raise serializers.ValidationError({'type': '[mileage type] is invalid. (parameter.type)'})

        validated_amount = data['amount']

        if validated_amount > 1_000_000:
            raise serializers.ValidationError(
                {'amount': '[mileage amount] should less than 1.000.000. (parameter.amount'})

        try:
            instance = Member.objects.only('no', 'member_id', 'name', 'milage').get(member_id=data['member_id'])
        except Exception as ex:  # noqa
            raise serializers.ValidationError({'member_id': '[mileage member_id] is invalid. (parameter.member_id)'})

        member_milage = instance.milage + validated_amount \
            if data['ctype'] == 'increase' else instance.milage - validated_amount

        if member_milage < 0:
            raise serializers.ValidationError({'amount': '[mileage amount] is not enough. (parameter.amount)'})

        data.update({
            'ctype': '+' if data['ctype'] == 'increase' else '-',
            'member_no': instance.no,
            'member_name': instance.name,
            'member_milage': member_milage,
        })
        return data

    def create(self, validated_data):
        with transaction.atomic():
            instance = Milage.objects.create(
                member_no=validated_data.get('member_no'),
                member_id=validated_data.get('member_id'),
                member_name=validated_data.get('member_name'),
                member_milage=validated_data.get('member_milage'),
                ctype=validated_data.get('ctype'),
                mtype='0',
                amount=validated_data.get('amount'),
                use_amount=0.0,
                title=validated_data.get('title', ''),
                reg_date=timezone.datetime.now().timestamp(),
                expire_date=0,
                expire='N',
                expire_sms='N',
                expire_email='N',
            )
            Member.objects.filter(member_id=instance.member_id).update(
                milage=validated_data.get('member_milage'))

        return instance.no

    class Meta:
        model = Milage
        fields = ['shop_no', 'case', 'member_id', 'group_name', 'available_points_increase',
                  'available_points_decrease', 'available_points_total', 'unavailable_points',
                  'order_date', 'issue_date', 'available_date', 'admin_id', 'admin_name', 'order_id', 'reason']

