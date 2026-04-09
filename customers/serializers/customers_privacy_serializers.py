import datetime

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from customers.models import Member, BizMember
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


class CustomerPrivacySerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(default=1, read_only=True, help_text="Shop Number")
    member_id = serializers.CharField(read_only=True, help_text='Member id')
    name = serializers.CharField(help_text='Customer name')
    name_english = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    name_phonetic = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    phone = serializers.CharField(help_text='Phone number')
    cellphone = serializers.CharField(source='cell', help_text='Phone number')
    email = serializers.CharField(help_text='Email')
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

    thirdparty_agree = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    wedding_anniversary = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    birthday = serializers.CharField(source='birth', help_text='Birthday')
    solar_calendar = CustomBooleanCalendarField(source='birth_type', help_text='''	
Whether it is a solar calendar

T: Solar calendar
F: Lunar calendar''')

    total_points = CustomFloatField(inp_field='total_points', source='milage', help_text='total points')
    available_points = CustomFloatField(inp_field='available_points', source='milage', help_text='available points')
    used_points = CustomFloatField(inp_field='used_points', source='milage', help_text='used points')

    city = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    state = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    address1 = serializers.CharField(source='addr1', help_text='Address 1')
    address2 = serializers.CharField(source='addr2', help_text='Address 2')
    group_no = serializers.CharField(source='level', help_text='''Group number

number of member group of the customer''')

    job_class = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    job = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    zip_code = serializers.CharField(source='zip', help_text='Zip code')
    created_date = UnixTimestampField(source='reg_date', read_only=True, help_text='Created date')

    member_authentication = serializers.SerializerMethodField(help_text='Member authentication')
    use_blacklist = CustomBooleanFromIntegerField(source='blacklist', help_text='''	
Whether the member is blocklisted

Whether customer is a blacklist or not. You may limit the customer action for log-in, purchase, and both log-in and 
purchase.

T: Set
F: Not set''')
    blacklist_type = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    last_login_date = UnixTimestampField(source='last_con', read_only=True, help_text='''Last login date

last login date of the customer''')
    member_authority = serializers.CharField(  # Not implemented
        read_only=True, default='C')

    nick_name = serializers.CharField(source='nick', help_text='Nickname')
    recommend_id = serializers.CharField(source='recom_member', help_text='''Referrer ID

referrer ID that customer entered when joined member''')
    residence = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    interest = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    gender = CustomGenderField(source='sex', help_text='''Gender

Gender of the customer

M: Male
F: Female''')

    member_type = serializers.SerializerMethodField(help_text='Member type')

    company_type = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    foreigner_type = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    authentication_method = serializers.SerializerMethodField(help_text='Method of verification')

    lifetime_member = CustomBooleanField(
        inpfname='lifetime_member', source='whole_mem',
        help_text='''Agree to shift to a permanent account

T: Agree F: Do not agree''')

    corporate_name = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    nationality = serializers.CharField(source='nations', help_text='''Nationality

If the customer is a "foreign member", the nationality of the customer''')
    shop_name = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    country_code = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    use_mobile_app = CustomBooleanField(
        inpfname='use_mobile_app', source='mobile', help_text='''Whether to use mobile app

T: Using mobile app
F: Do not using mobile app''')
    join_path = serializers.CharField(source='join_ref', help_text='Sign up path')

    fixed_group = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    refund_bank_code = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    refund_bank_account_no = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    refund_bank_account_holder = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    company_condition = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    company_line = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    sns_list = serializers.CharField(  # need to check
        source='login_type', help_text='sns list')
    account_reactivation_date = serializers.IntegerField(  # Not implemented
        read_only=True, default=None)
    available_credits = CustomFloatField(inp_field='available_credits', source='emoney', help_text='available credits')
    additional_information = serializers.SerializerMethodField(help_text="""Additional information list

Additional information of the customer""")

    def __init__(self, *args, **kwargs):
        fields = kwargs.pop("fields", None)

        if fields:
            for item in dict(self.fields):
                if item not in fields:
                    self.fields.pop(item)

        super().__init__(*args, **kwargs)

    @extend_schema_field({'type': 'string', 'example': 'F'})
    def get_member_authentication(self, obj):
        if obj.checker_1 == 'Y':
            return 'B'
        if obj.number_14_limit == "Y" and obj.number_14_limit_agree == "Y":
            return 'J'
        return 'F'

    @extend_schema_field({'type': 'string', 'example': 'm'})
    def get_authentication_method(self, obj):
        if obj.reg_sms == 'Y' and obj.reg_email == 'Y':
            return 'm,e'
        if obj.reg_sms == 'Y':
            return 'm'
        if obj.reg_email == 'Y':
            return 'e'
        return None

    @extend_schema_field({'type': 'string', 'example': 'p'})
    def get_member_type(self, obj):
        if obj.no in self.context['biz_customer_refs']:
            return 'p'
        return 'c'

    @extend_schema_field({'type': 'string', 'example': []})
    def get_additional_information(self, obj):
        return [
            {
                "key": "add0",
                "value": obj.add_info0,
            },
            {
                "key": "add1",
                "value": obj.add_info1
            },
            {
                "key": "add2",
                "value": obj.add_info2
            },
        ]

    class Meta:
        model = Member
        fields = ["shop_no", "member_id", "name", "name_english", "name_phonetic", "phone", "cellphone", "email",
                  "sms", "news_mail", "thirdparty_agree", "wedding_anniversary", "birthday", "solar_calendar",
                  "total_points", "available_points", "used_points", "city", "state", "address1", "address2",
                  "group_no", "job_class", "job", "zip_code", "created_date", "member_authentication",
                  "use_blacklist", "blacklist_type", "last_login_date", "member_authority", "nick_name",
                  "recommend_id", "residence", "interest", "gender", "member_type", "company_type",
                  "foreigner_type", "authentication_method", "lifetime_member", "corporate_name", "nationality",
                  "shop_name", "country_code", "use_mobile_app", "join_path", "fixed_group", "refund_bank_code",
                  "refund_bank_account_no", "refund_bank_account_holder", "company_condition", "company_line",
                  "sns_list", "account_reactivation_date", "available_credits", "additional_information",
                  ]


class CustomerPrivacyAdditionalInformationSerializer(BaseSerializer):
    key = serializers.CharField(required=True, help_text='Key')
    value = serializers.CharField(required=True, help_text='Value')

    @staticmethod
    def validate_key(key):
        if key not in ('add0', 'add1', 'add2'):
            raise serializers.ValidationError('[additional_information key] should be in add0, add1, add2. '
                                              '(parameter.key)')

        return key


class CustomerPrivacyUpdateSerializer(CustomerPrivacySerializer):
    additional_information = CustomerPrivacyAdditionalInformationSerializer(
        required=False, many=True, help_text='Additional information')

    @staticmethod
    def validate_additional_information(additional_information):

        if not isinstance(additional_information, list):
            raise serializers.ValidationError('[additional_information] should be a list '
                                              '(parameter.additional_information)')

        return additional_information

    def update(self, instance, validated_data):
        instance.member_id = validated_data.get('member_id', instance.member_id)
        instance.name = validated_data.get('name', instance.name)
        instance.phone = validated_data.get('phone', instance.phone)
        instance.cell = validated_data.get('cell', instance.cell)
        instance.sms = validated_data.get('sms', instance.sms)
        instance.mailing = validated_data.get('mailing', instance.mailing)
        instance.birth = validated_data.get('birth', instance.birth)
        instance.birth_type = validated_data.get('birth_type', instance.birth_type)
        instance.milage = validated_data.get('milage', instance.milage)
        instance.addr1 = validated_data.get('addr1', instance.addr1)
        instance.addr2 = validated_data.get('addr2', instance.addr2)
        instance.level = validated_data.get('level', instance.level)
        instance.zip = validated_data.get('zip', instance.zip)
        instance.blacklist = validated_data.get('blacklist', instance.blacklist)
        instance.last_con = validated_data.get('last_con', instance.last_con)
        instance.nick = validated_data.get('nick', instance.nick)
        instance.recom_member = validated_data.get('recom_member', instance.recom_member)
        instance.sex = validated_data.get('sex', instance.sex)
        instance.whole_mem = validated_data.get('whole_mem', instance.whole_mem)
        instance.nations = validated_data.get('nations', instance.nations)
        instance.mobile = validated_data.get('mobile', instance.mobile)
        instance.join_ref = validated_data.get('join_ref', instance.join_ref)
        instance.login_type = validated_data.get('login_type', instance.login_type)
        instance.emoney = validated_data.get('emoney', instance.emoney)

        additional_information = validated_data.get('additional_information', None)

        if isinstance(additional_information, list):
            for add_info in additional_information:
                if add_info.get('key', '') == 'add0':
                    instance.add_info0 = add_info.get('value', instance.add_info0)
                if add_info.get('key', '') == 'add1':
                    instance.add_info1 = add_info.get('value', instance.add_info1)
                if add_info['key'] == 'add2':
                    instance.add_info2 = add_info.get('value', instance.add_info2)
        instance.save()

        return instance

    class Meta:
        model = Member
        fields = ["shop_no", "member_id", "name", "name_english", "name_phonetic", "phone", "cellphone", "email",
                  "sms", "news_mail", "thirdparty_agree", "wedding_anniversary", "birthday", "solar_calendar",
                  "total_points", "available_points", "used_points", "city", "state", "address1", "address2",
                  "group_no", "job_class", "job", "zip_code", "created_date", "member_authentication",
                  "use_blacklist", "blacklist_type", "last_login_date", "member_authority", "nick_name",
                  "recommend_id", "residence", "interest", "gender", "member_type", "company_type",
                  "foreigner_type", "authentication_method", "lifetime_member", "corporate_name", "nationality",
                  "shop_name", "country_code", "use_mobile_app", "join_path", "fixed_group", "refund_bank_code",
                  "refund_bank_account_no", "refund_bank_account_holder", "company_condition", "company_line",
                  "sns_list", "account_reactivation_date", "available_credits", "additional_information",
            ]


class CustomerPrivacyDetailQueryParamsSerializer(BaseSerializer):
    fields = serializers.CharField(required=False, help_text='Use the "fields" parameter to view specific details')

    @staticmethod
    def validate_fields(fields):
        try:
            return [field.strip() for field in fields.split(',')]
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[fields] is invalid. (parameter.fields)')


class CustomerPrivacyQueryParamsSerializer(BaseSerializer):
    shop_no = serializers.IntegerField(default=1, help_text='Shop Number')
    member_id = serializers.CharField(required=False, help_text="Search a specific member using member id")
    start_date = serializers.DateField(required=False, help_text='Search Start Date', format='%Y-%m-%d')
    end_date = serializers.DateField(required=False, help_text='Search End Date', format='%Y-%m-%d')
    fields = serializers.CharField(required=False, help_text='Use the "fields" parameter to view specific details')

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
            return member_id.strip()
        except Exception as ex:
            print(ex)
            raise serializers.ValidationError('[member_id] is invalid. (parameter.member_id)')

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


class CustomerPrivacyDeleteQueryParamsSerializer(BaseSerializer):
    shop_no = serializers.IntegerField(required=False, help_text='Shop Number')
    member_id = serializers.CharField(help_text='Member id')
    is_point_check = serializers.CharField(required=False, help_text='''Whether to delete customer accounts with 
     points

F: NO
T: YES''')
