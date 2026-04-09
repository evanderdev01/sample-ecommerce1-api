from datetime import datetime
import hashlib
import uuid  # for generating unique identifiers
from deep_translator import GoogleTranslator
import logging
import random
import string

product_base_field_mapping = {
    # "shop_no": ["nstoreid"],
    "product_no": ["no"],
    # "hash": ["hash"],
    "product_code": ["code"],
    "custom_product_code": ["code"],
    # "prd_type": ["prd_type"],
    "internal_product_name": ["name_referer"],
    "product_name": ["name"],
    "supply_product_name": ["origin_name"],
    "price": ["sell_prc"],
    "supply_price": ["origin_prc"],
    "display": ["stat"],
    "selling": ["stat"],
    "tax_type": ["tax_free"],
    "detail_image": ["updir", "upfile2"],

    "list_image": ["updir", "upfile3"],
    "additional_image": ["updir", "upfile4"],
    "sold_out": ["stat"],
    "shipping_fee_by_product": ["delivery_set"],
    "shipping_fee_type": ["free_delivery", "delivery_set"],
    # "seller": ["seller"],
    # "origin_name": ["origin_name"],
    # "origin_price": ["origin_prc"],
    # "sell_price": ["sell_prc"],
    # "normal_price": ["normal_prc"],
    # "stat": ["stat"],
    "summary_description": ["content1"],
    "price_content": ["sell_prc_consultation"],
    "minimum_quantity": ["min_ord"],
    "maximum_quantity": ["max_ord"],
    # "maximum_quantity_member": ["max_ord_mem"],
    # "updir": ["updir"],
    # "upfile1": ["upfile1"],
    # "upfile2": ["upfile2"],
    # "upfile3": ["upfile3"],
    # "upfile4": ["upfile4"],
    # "images": ["updir", "upfile1", "upfile2", "upfile3", "upfile4"],
    # "origin_place_no": ["ori_no"],
    "hscode": ["hs_code"],
    "product_weight": ["weight"],
    "created_date": ["reg_date"],
    "updated_date": ["edt_date"],
    "product_bundle": ["prd_type"],
}

products_field_mapping = {
    **product_base_field_mapping,
    # "hit_view": ["hit_view"],
    # "hit_order": ["hit_order"],
    # "hit_sales": ["hit_sales"],
    # "hit_wish": ["hit_wish"],
    # "hit_cart": ["hit_cart"],
}
product_resource_field_mapping = {
    **product_base_field_mapping,
    "keyword": ["keyword"],
    "use_naverpay": ["use_talkpay"],
    "use_kakaopay": ["use_talkstore"],
    "icon": ["icons"],
    "list_icon": ["icon"],
    "icons": ["icons"],
    "category": ["no"],
    "description": ["content2"],
    # "commoninfo": ["content3", "content4", "content5"],
    # "perm_lst": ["perm_lst"],
    # "perm_dtl": ["perm_dtl"],
    # "perm_sch": ["perm_sch"],
}

# product_options_parent_to_serializer_field_mapping = {
#
#     "options": ["option_code", "option_name", "option_value", "required_option", "option_display_type"],
#     "use_additional_option": ["option_preset_code"],
#
# }
#
# products_options_field_mapping = {
#     'product_no': ['pno'],
#     'option_code': ['no'],
#     'has_option': ['pno'],
#     'option_preset_code': ['opno'],
#     'options': ['no', 'opno', 'chip_idx', 'iname', 'add_price'],
#     'use_additional_option': ['opno'],
#     'additional_options': ['no', 'opno', 'max_val'],
# }

variants_field = [
    "shop_no", "variant_code", "options", "custom_variant_code", "display", "selling", "additional_amount",
    "use_inventory", "important_inventory", "inventory_control_type", "display_soldout", "quantity",
    "safety_inventory", "image", "duplicated_custom_variant_code", "product_no",]

variants_embed_field = ["inventories"]


products_field = ["shop_no", "product_no", "product_code", "custom_product_code", "internal_product_name",
                  "product_name", "eng_product_name", "supply_product_name", "model_name", "price_excluding_tax",
                  "price", "supply_price", "display", "selling", "product_condition", "product_used_month",
                  "summary_description", "margin_rate", "tax_calculation", "tax_type", "tax_rate", "price_content",
                  "buy_limit_by_product", "buy_limit_type", "buy_group_list", "buy_member_id_list", "use_naverpay",
                  "repurchase_restriction", "single_purchase_restriction", "buy_unit_type", "buy_unit",
                  "order_quantity_limit_type", "minimum_quantity", "maximum_quantity", "points_by_product",
                  "points_setting_by_payment", "points_amount", "except_member_points", "product_volume",
                  "adult_certification", "detail_image", "list_image", "tiny_image", "small_image", "additional_image",
                  "manufacturer_code", "trend_code", "brand_code", "supplier_code", "made_date", "release_date",
                  "expiration_date", "origin_classification", "origin_place_no", "origin_place_value", "made_in_code",
                  "icon_show_period", "hscode", "product_weight", "product_material", "created_date", "updated_date",
                  "english_product_material", "cloth_fabric", "approve_status", "sold_out", "use_naverpay",
                  "naverpay_type", "use_kakaopay", "retail_price", "classification_code", "shipping_area",
                  "additional_price", "clearance_category_eng", "clearance_category_kor", "clearance_category_code",
                  "exposure_limit_type", "exposure_group_list", "set_product_type", "shipping_fee_by_product",
                  "shipping_fee_type", "main", "market_sync", "product_bundle",
                  ]

products_resource_field = products_field + [
    "product_tag", "icon", "list_icon", "category", "description", "project_no", "mobile_description",
    "separated_mobile_description", "payment_info", "shipping_info", "exchange_info", "service_info",
    "product_tax_type_text", "country_hscode", "simple_description", "has_option", "option_type",
    "shipping_calculation", "shipping_method", "prepaid_shipping_fee", "shipping_period", "shipping_scope",
    "shipping_rates", "origin_place_code", "additional_information", "image_upload_type",
    "relational_product", "select_one_by_option", "translated_additional_description", "translated_description",]

products_embed_fields = ['variants', 'options']

now = datetime.now()


def generate_product_hash():
    # Create a hash object using SHA-256 algorithm
    hash_object = hashlib.sha256(str(uuid.uuid4()).encode())

    # Get the hexadecimal representation of the hash and convert to uppercase
    hex_digest = hash_object.hexdigest().upper()

    # Take the first 32 characters from the hexadecimal representation
    hash_32_char = hex_digest[:32]

    return hash_32_char


def generate_barcode():
    # Get current date in YYYYMMDD format
    date_str = datetime.now().strftime('%Y%m%d-')
    # Generate a random number and concatenate with current time
    random_number = random.randint(0, 65536)
    time_str = str(int(datetime.now().timestamp()))
    combined_str = time_str + str(random_number)
    # Create MD5 hash of the combined string
    md5_hash = hashlib.md5(combined_str.encode()).hexdigest()
    # Take the first 7 characters, convert to uppercase
    code = md5_hash[:7].upper()

    return 'API' + date_str + code


def generate_product_code():
    date_part = datetime.now().strftime("%d%m%y")
    letters_part = ''.join(random.choice(string.ascii_uppercase) for _ in range(6))
    return date_part + letters_part


def translate_from_korean_to_english(to_translate: str = ''):
    return GoogleTranslator(source='ko', target='english').translate(to_translate)


class ExcludeSpecificLogsFilter(logging.Filter):
    def filter(self, record):
        unwanted_messages = [
            "SELECT VERSION()",
            "SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED",
            "FROM information_schema.tables",
            "django", "oauth2"
        ]
        for message in unwanted_messages:
            try:
                if message in record.args[1]:
                    return False  # Exclude the log record if it contains unwanted message
            except Exception as ex:
                print(ex)
                return False
        return True  # Include all other log records
