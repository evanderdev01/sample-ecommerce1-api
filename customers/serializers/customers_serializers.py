from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from customers.models import Member
from utils.base_serializer import CustomFloatField, BaseSerializer, CustomBooleanField, UnixTimestampField, \
    BaseModelSerializer


@extend_schema_field(OpenApiTypes.STR)
class CustomBooleanFromIntegerField(serializers.Field):
    def to_representation(self, value):
        return "T" if value == 1 else "F"

    def to_internal_value(self, data):
        return data


@extend_schema_field(OpenApiTypes.STR)
class CustomBooleanCalendarField(serializers.Field):
    def to_representation(self, value):
        if value == "남":
            return "M"
        if value == "여":
            return "F"
        return None

    def to_internal_value(self, data):
        return data


@extend_schema_field(OpenApiTypes.STR)
class CustomGenderField(serializers.Field):
    def to_representation(self, value):
        return "T" if value == "양" else "F"

    def to_internal_value(self, data):
        return data


class CustomerSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(default=1, read_only=True, help_text="Shop Number")
    member_id = serializers.CharField(help_text='Member id')
    group_no = serializers.IntegerField(source='level', help_text='''Group number

number of member group of the customer''')
    member_authentication = serializers.SerializerMethodField(help_text='Member authentication')
    use_blacklist = CustomBooleanFromIntegerField(source='blacklist', help_text='''	
Whether the member is blocklisted

Whether customer is a blacklist or not. You may limit the customer action for log-in, purchase, and both log-in and 
purchase.

T: Set
F: Not set''')
    blacklist_type = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    authentication_method = serializers.SerializerMethodField(help_text='Method of verification')
    sms = CustomBooleanField(inpfname='sms', help_text='''Whether to receive SMS

Whether receive SMS or not. 'Do not receive' status receives only important mail such as order status, service 
information.

T: Receive
F: Do not receive''')
    news_mail = CustomBooleanField(inpfname='news_mail', source='mailing', help_text='''Whether to receive news mails

Whether receive email or not. 'Do not receive' status receives only important mail such as order status, service 
information.

T: Receive
F: Do not receive
D: Never receive email''')
    solar_calendar = CustomBooleanCalendarField(source='birth_type', help_text='''	
Whether it is a solar calendar

T: Solar calendar
F: Lunar calendar''')
    total_points = CustomFloatField(inp_field='total_points', source='milage', help_text='total points')
    available_points = CustomFloatField(inp_field='available_points', source='milage', help_text='available points')
    used_points = CustomFloatField(inp_field='used_points', source='milage', help_text='used points')
    last_login_date = UnixTimestampField(source='last_con', help_text='''Last login date

last login date of the customer''')
    created_date = UnixTimestampField(source='reg_date', help_text='Created date')
    gender = CustomGenderField(source='sex', help_text='''Gender

Gender of the customer

M: Male
F: Female''')
    use_mobile_app = CustomBooleanField(
        inpfname='use_mobile_app', source='mobile', help_text='''Whether to use mobile app

T: Using mobile app
F: Do not using mobile app''')
    available_credits = CustomFloatField(inp_field='available_credits', source='emoney', help_text='available credits')
    fixed_group = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_member_authentication(self, obj):
        return 'T' if obj.reg_email == 'Y' or obj.reg_sms == 'Y' else 'F'

    @extend_schema_field({'type': 'string', 'example': 'm'})
    def get_authentication_method(self, obj):
        if obj.checker_1 == 'Y':
            return 'B'
        if obj.number_14_limit == "Y" and obj.number_14_limit_agree == "Y":
            return 'J'
        # --- checking... ---
        return 'F'

    class Meta:
        model = Member
        fields = ('shop_no', 'member_id', 'group_no', 'member_authentication', 'use_blacklist', 'blacklist_type',
                  'authentication_method', 'sms', 'news_mail', 'solar_calendar', 'total_points', 'available_points',
                  'used_points', 'last_login_date', 'created_date', 'gender', 'use_mobile_app', 'available_credits',
                  'fixed_group')


class CustomerQueryParamsSerializer(BaseSerializer):
    shop_no = serializers.IntegerField(default=1, help_text='Shop Number')
    cellphone = serializers.CharField(required=False, help_text="""Mobile

You can search multiple item with ,(comma)""")
    member_id = serializers.CharField(required=False, help_text="""Member id

You can search multiple item with ,(comma)""")

    @staticmethod
    def validate_cellphone(cellphone):
        try:
            return [cell.strip() for cell in cellphone.split(',')]
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[cellphone] is invalid. (parameter.cellphone)')

    @staticmethod
    def validate_member_id(member_id):
        try:
            return [m_id.strip() for m_id in member_id.split(',')]
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[member_id] is invalid. (parameter.member_id)')


class CustomerDeleteQueryParamsSerializer(BaseSerializer):
    shop_no = serializers.IntegerField(required=False, help_text='Shop Number')
    member_id = serializers.CharField(help_text='Member id')
    is_point_check = serializers.CharField(required=False, help_text='''Whether to delete customer accounts with 
     points

F: NO
T: YES''')


class CustomerDeleteSerializer(BaseSerializer):
    shop_no = serializers.IntegerField(required=False, default=1, help_text='Shop Number')
    member_id = serializers.CharField(required=False, default="sampleid", help_text='Member id')
