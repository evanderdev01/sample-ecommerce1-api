from rest_framework import serializers

from store.models import PartnerShop
from utils.base_serializer import BaseModelSerializer, UnixTimestampField


class PartnerShopSerializer(BaseModelSerializer):
    shop_no = serializers.IntegerField(source='no', read_only=True, default=1, help_text="Shop Number")
    shop_name = serializers.CharField(source='corporate_name', help_text="Shop name")
    # stat = serializers.CharField(help_text="Contract status: 1. Application 2. Normal 3. Hold 4. Expired")
    mall_id = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    base_domain = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    primary_domain = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    company_registration_no = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    company_name = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    # biz_num = serializers.CharField(help_text="Business Number")
    # com_num = serializers.CharField(help_text="Mail order report number")
    # service_type1 = serializers.CharField(help_text="Business type")
    # service_type2 = serializers.CharField(help_text="Sectors")

    president_name = serializers.CharField(source='ceo', help_text="""CEO

The name of the representative registered at the time of business registration.""")

    company_condition = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    company_line = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    country = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    country_code = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    zipcode = serializers.CharField(help_text="""Zipcode

Postal code of your business""")
    address1 = serializers.CharField(source="addr1", help_text="""Address 1

Business address (city / county / province)""")
    address2 = serializers.CharField(source="addr2", help_text="""Address 2

Business address (street address)""")
    phone = serializers.CharField(source='cell', help_text="Office phone number")
    fax = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    email = serializers.CharField(help_text="""Email

Mail address to receive when the operator receives automatic mail""")
    notification_only_email = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    mall_url = serializers.CharField(source='siteurl', help_text="Shopping mall address")

    mail_order_sales_registration = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    mail_order_sales_registration_number = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    missing_report_reason_type = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    missing_report_reason = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    about_us_contents = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    company_map_url = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    customer_service_phone = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    customer_service_email = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    customer_service_fax = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    customer_service_sms = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    customer_service_hours = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    privacy_officer_name = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    privacy_officer_position = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    privacy_officer_department = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    privacy_officer_phone = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    privacy_officer_email = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    contact_us_mobile = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    contact_us_contents = serializers.CharField(  # Not implemented
        read_only=True, default=None)
    sales_product_categories = serializers.CharField(  # Not implemented
        read_only=True, default=None)

    # title = serializers.CharField(help_text="Title")
    # content = serializers.CharField(help_text="Detail")
    # bank_name = serializers.CharField(help_text="Account holder")
    # bank = serializers.CharField(help_text="Name of bank")
    # bank_account = serializers.CharField(help_text="Account number")
    # partner_rate = serializers.CharField(help_text="Commission rate")
    # dates = UnixTimestampField(help_text="Contract start date")
    # datee = UnixTimestampField(help_text="Contract end date")
    # account_dates = serializers.CharField(help_text="Settlement date")
    # updir = serializers.CharField(help_text="File path")
    # upfile1 = serializers.CharField(help_text="File name")
    # reg_date = UnixTimestampField(help_text="Registration date")
    # partner_sms_use = serializers.CharField()
    # partner_sms = serializers.CharField()
    # partner_email = serializers.CharField()
    # partner_email_use = serializers.CharField()
    # night_sms_start = serializers.CharField()
    # night_sms_end = serializers.CharField()

    # @staticmethod
    # def validate_stat(stat):
    #     if stat not in ('1', '2', '3', '4'):
    #         raise serializers.ValidationError('[stat] is invalid. (parameter.stat)')
    #
    #     return stat
    #
    # def create(self, validated_data):
    #     return PartnerShop.objects.create(**validated_data)
    #
    # def update(self, instance, validated_data):
    #     instance.stat = validated_data.get('stat', instance.stat)
    #     instance.corporate_name = validated_data.get('corporate_name', instance.corporate_name)
    #     instance.biz_num = validated_data.get('biz_num', instance.biz_num)
    #     instance.com_num = validated_data.get('com_num', instance.com_num)
    #     instance.service_type1 = validated_data.get('service_type1', instance.service_type1)
    #     instance.service_type2 = validated_data.get('service_type2', instance.service_type2)
    #     instance.ceo = validated_data.get('ceo', instance.ceo)
    #     instance.zipcode = validated_data.get('zipcode', instance.zipcode)
    #     instance.addr1 = validated_data.get('addr1', instance.addr1)
    #     instance.addr2 = validated_data.get('addr2', instance.addr2)
    #     instance.email = validated_data.get('email', instance.email)
    #     instance.cell = validated_data.get('cell', instance.cell)
    #     instance.siteurl = validated_data.get('siteurl', instance.siteurl)
    #     instance.title = validated_data.get('title', instance.title)
    #     instance.content = validated_data.get('content', instance.content)
    #     instance.bank_name = validated_data.get('bank_name', instance.bank_name)
    #     instance.bank = validated_data.get('bank', instance.bank)
    #     instance.bank_account = validated_data.get('bank_account', instance.bank_account)
    #     instance.partner_rate = validated_data.get('partner_rate', instance.partner_rate)
    #     instance.dates = validated_data.get('dates', instance.dates)
    #     instance.datee = validated_data.get('datee', instance.datee)
    #     instance.account_dates = validated_data.get('account_dates', instance.account_dates)
    #     instance.updir = validated_data.get('updir', instance.updir)
    #     instance.upfile1 = validated_data.get('upfile1', instance.upfile1)
    #     instance.reg_date = validated_data.get('reg_date', instance.reg_date)
    #     instance.partner_sms_use = validated_data.get('partner_sms_use', instance.partner_sms_use)
    #     instance.partner_sms = validated_data.get('partner_sms', instance.partner_sms)
    #     instance.partner_email = validated_data.get('partner_email', instance.partner_email)
    #     instance.partner_email_use = validated_data.get('partner_email_use', instance.partner_email_use)
    #     instance.night_sms_start = validated_data.get('night_sms_start', instance.night_sms_start)
    #     instance.night_sms_end = validated_data.get('night_sms_end', instance.night_sms_end)
    #
    #     instance.save()
    #
    #     return instance

    # def __init__(self, *args, **kwargs):
    #     retrieve_fields = kwargs.pop('retrieve_fields', None)
    #
    #     if retrieve_fields:
    #         for item in dict(self.fields):
    #             if item not in retrieve_fields:
    #                 self.fields.pop(item)
    #
    #     super().__init__(*args, **kwargs)

    class Meta:
        model = PartnerShop
        fields = ["shop_no", "shop_name", "mall_id", "base_domain", "primary_domain", "company_registration_no",
                  "company_name", "president_name", "company_condition", "company_line", "country", "country_code",
                  "zipcode", "address1", "address2", "phone", "fax", "email", "notification_only_email", "mall_url",
                  "mail_order_sales_registration", "mail_order_sales_registration_number",
                  "missing_report_reason_type", "missing_report_reason", "about_us_contents", "company_map_url",
                  "customer_service_phone", "customer_service_email", "customer_service_fax", "customer_service_sms",
                  "customer_service_hours", "privacy_officer_name", "privacy_officer_position",
                  "privacy_officer_department", "privacy_officer_phone", "privacy_officer_email", "contact_us_mobile",
                  "contact_us_contents", "sales_product_categories",
                  ]
