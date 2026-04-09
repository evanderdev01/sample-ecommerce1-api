from rest_framework import serializers


class ShippingSerializer(serializers.ModelSerializer):
    shop_no = serializers.IntegerField(default=1, help_text="Shop Number")
    shipping_method = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="Shipping method")
    shipping_etc = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="Other shipping methods")
    shipping_type = serializers.CharField(source='overseas_delivery',
                                          help_text="""Domestic/International shipping

A: Domestic shipping
C: International shipping
B:Domestic/International shipping""")
    international_shipping_fee_criteria = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="""International shipping fee type

B: Store-assigned shipping rates
E: Automatically calculated rates (EMS)""")
    shipping_period = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="Shipping period")
    product_weight = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="Product weight"
    )
    shipping_fee_type = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="""Shipping fee type

T: Free shipping R: Fixed rate M: Charge according to purchase amount D: Use different shipping charges per different 
purchase amount W: Use different shipping charges by product weight C: Use different shipping charges by quantity 
N: Use different shipping charges per different quantity""")
    shipping_fee = serializers.CharField(required=False, allow_blank=True, allow_null=True, help_text="shipping fee")
    free_shipping_price = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="""Free shipping threshold

Set shipping cost > Use if it is charged according to the purchase amount""")
    shipping_fee_by_quantity = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="""Quantity-based shipping rates

Set shipping cost > Use when shipping is charged in proportion to the quantity of the product""")
    shipping_rates = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="Advanced shipping rates setting")
    shipping_fee_criteria = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="""shipping fee criteria

D: based on regular price before discount (Recommended)
L: Based on final order (payment) amount
A: Based on paid amount
after discounts
R: By total sales""")
    prepaid_shipping_fee = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="""POD / Prepayment settings

C: Pay on delivery
P: Prepay
B: Pay on delivery / Prepay""")
    oversea_shipping_country = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="""settings for shipping countries

T: selected countries only
F: ship to all countries""")
    oversea_shipping_country_list = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="Shipping country")
    country_shipping_fee = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="""settings for shipping fee by country

T: Enable
F: Disable""")
    country_shipping_fee_list = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="Shipping fee by country")
    international_shipping_insurance = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="""International shipping insurance

T: Enable
F: Disable""")
    return_address = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="Return address")
    package_volume = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="Parcel specifications")
    wished_delivery_date = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="Desired delivery date")
    wished_delivery_time = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="Desired delivery time")
    hs_code = serializers.CharField(required=False, allow_blank=True, allow_null=True, help_text="HS code")
    country_hs_code = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="HS code per country")
    supplier_shipping_fee = serializers.CharField(
        required=False, allow_blank=True, allow_null=True, help_text="""Whether supplier shipping fee is enabled

T: Yes
F: No""")

    class Meta:
        fields = ["shop_no", "shipping_method", "shipping_etc", "shipping_type", "international_shipping_fee_criteria",
                  "shipping_period", "product_weight", "shipping_fee_type", "shipping_fee", "free_shipping_price",
                  "shipping_fee_by_quantity", "shipping_rates", "shipping_fee_criteria", "prepaid_shipping_fee",
                  "oversea_shipping_country", "oversea_shipping_country_list", "country_shipping_fee",
                  "country_shipping_fee_list", "international_shipping_insurance", "return_address",
                  "package_volume", "wished_delivery_date", "wished_delivery_time", "hs_code", "country_hs_code",
                  "supplier_shipping_fee"]
