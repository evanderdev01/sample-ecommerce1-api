import random
import string

from django.utils import timezone

from orders.models.orders_models import Order

orders_model_fields = [
    "no", "ono", "x_order_id", "mobile", "status", "has_set", "member_no",
    "member_id", "date1", "date2", "date3", "date4", "date5", "date6", "buyer_name", "buyer_email", "buyer_phone",
    "buyer_cell", "buyer_zip", "buyer_addr1", "buyer_addr2", "addressee_name", "addressee_id", "addressee_phone",
    "addressee_cell", "addressee_zip", "addressee_addr1", "addressee_addr2", "dlv_memo", "mng_memo", "total_prc",
    "milage_prc", "emoney_prc", "point_use", "pay_prc", "prd_prc", "dlv_prc", "prd_dlv_prc", "pay_type", "bank",
    "bank_name", "total_milage", "title", "sms",
    "mail_send", "card_fail", "dlv_no", "dlv_code", "dlv_date", "tax_receipt",
    "extra1", "conversion",
    "postpone_yn", "checkout", "cart_weight", "memo_cnt", "delivery_com",
    "talkstore", "smartstore", "sale2_dlv",
    "sale4_dlv", "add_info0", "add_info1", "add_info2", "tax"]

orders_mapping_fields = {
    "order_id": ["ono"],
    "member_id": ["member_id"],
    "member_email": ["member_id"],
    "member_authentication": ["member_id"],
    "initial_order_amount": ["sale1", "sale2", "sale3", "sale4", "sale5", "sale6", "sale7", "sale8", "sale9",
                             "total_prc", "dlv_prc", "milage_prc", "emoney_prc", "pay_prc", "tax", ],
    "actual_order_amount": ["sale1", "sale2", "sale3", "sale4", "sale5", "sale6", "sale7", "sale8", "sale9",
                            "total_prc", "dlv_prc", "milage_prc", "emoney_prc", "pay_prc", "tax", ],
    "billing_name": ["buyer_name"],
    "bank_code": ["bank"],
    "bank_code_name": ["bank_name"],
    "payment_method": ["pay_type"],
    "payment_method_name": ["pay_type"],
    "paid": ["date2"],
    "cancelled": ["status"],
    "order_date": ["date1"],
    "first_order": ["ono", "member_id"],
    "payment_date": ["date2"],
    "order_from_mobile": ["mobile"],
    "bank_account_no": ["bank"],
    "bank_account_owner_name": ["bank"],
    "payment_amount": ["pay_prc"],
    "cancel_date": [""],
    "order_place_id": ["talkstore", "smartstore"],
    "payment_confirmation": ["date2"],
    "postpay": ["pay_type"],
    "shipping_type": ["delivery_com"],
    "shipping_type_text": ["delivery_com"],
    "shipping_status": ["status"],
    "shipping_fee_detail": ["dlv_prc"],
    "total_supply_price": ["ono"],
    "naver_point": ["point_use"],
    "additional_order_info_list": ["add_info0", "add_info1", "add_info2"],
    "multiple_addresses": ["ono"],
    "first_payment_method": ["pay_type"],
}


order_serializer_fields = [
    "shop_no", "currency", "order_id", "market_id", "market_order_info",  "member_id", "member_email",
    "member_authentication", "billing_name", "bank_code", "bank_code_name", "payment_method",
    "payment_method_name", "payment_gateway_name", "sub_payment_method_name", "sub_payment_method_code",
    "transaction_ids", "paid", "cancelled", "order_date", "first_order", "payment_date",
    "order_from_mobile", "use_escrow", "group_no_when_ordering", "initial_order_amount",
    "actual_order_amount", "bank_account_no", "bank_account_owner_name", "market_seller_id",
    "payment_amount", "cancel_date", "order_place_name", "order_place_id", "payment_confirmation",
    "commission", "postpay", "admin_additional_amount", "additional_shipping_fee",
    "international_shipping_insurance", "additional_handling_fee", "shipping_type", "shipping_type_text",
    "shipping_status", "wished_delivery_date", "wished_delivery_time", "wished_carrier_id",
    "wished_carrier_name", "return_confirmed_date", "total_supply_price", "naver_point",
    "additional_order_info_list", "store_pickup", "easypay_name", "loan_status", "subscription",
    "shipping_fee_detail", "regional_surcharge_detail", "multiple_addresses", "exchange_rate",
    "first_payment_method", "naverpay_payment_information", "market_discount_info", "include_tax",
    "tax_detail", "service_type", "service_data",'social_member_code', 'social_name',
]


order_products_fields = [
    "no", "ono", "pno", "status", "pay_status", "dlv_status", "decide_status", "date1", "date2", "date3", "date4",
    "date5", "date6", "name", "buy_ea", "sell_prc", "total_prc", "prd_dlv_prc", "milage", "total_milage",
    "member_milage", "event_milage",  "option", "option_prc", "option_idx", "complex_no", "dlv_hold", "addr_changed",
    "no_cpn", "repay_prc", "repay_milage", "repay_date", "repay_prd_dlv_prc", "dlv_no", "dlv_code", "dlv_hold_order",
    "checkout_ono", "sale0", "sale1", "sale2", "sale3", "sale4", "sale5", "sale6", "sale7", "sale8", "sale9",
    "r_name", "r_zip", "r_addr1", "r_addr2", "r_phone", "r_cell", "r_message", "fee_rate", "fee_prc", "dlv_type",
    "cpn_rate", "cpn_fee", "set_pno",]

order_embed_fields = [
    "items", "receivers", "buyer", "cancellation", "exchange", "returns", "refunds"
    # "benefits", "coupons", "return", "cancellation", "exchange", "refunds"
]

order_buyer_field_mapping = {
    "name":  "buyer_name",
    "email": "buyer_email",
    "phone": "buyer_phone",
    "cellphone": "buyer_cell",
    "buyer_zipcode": "buyer_zip",
    "buyer_address1": "buyer_addr1",
    "buyer_address2": "buyer_addr2",
}


def generate_order_number():
    while True:
        date_str = timezone.now().strftime('%Y%m%d')  # Use Django's timezone
        unique_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
        order_number = f"{date_str}-{unique_str}"
        if not Order.objects.filter(ono=order_number).exists():
            return order_number


def manipulate_input_order_code(order_code):
    parts = order_code.split('-')
    order_id = '-'.join(parts[:-1])
    order_product_no = int(parts[-1])
    return order_id, order_product_no

