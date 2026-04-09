CONST_PAY_STATUS = {
    "PAY_WAITING": "결제대기",
    "PAYED": "결제완료"
}

CONST_DLV_STATUS = {
    "PLACE_HOLD": "배송보류",
    "PLACE": "배송대기",
    "DELIVERING": "배송중",
    "DELIVERED": "배송완료"
}

CONST_DECIDE_STATUS = {
    "DECIDED": "구매확정",
    "DECIDED_REJECT": "구매확정 철회"
}

CONST_ETC_STATUS = {
    "PG_WAITING": "승인대기",
    "PG_FAILD": "승인실패",
    "TRASHBOX": "삭제",
    "OUT_OF_STOCK": "재고확인중",
    "BANK_CONFLICT": "동명이인입금"
}

CONST_PAYTYPES = {
    1: '신용카드', 2: '무통장 입금', 3: '적립금', 4: '가상계좌', 5: '계좌이체', 6: '예치금', 7: '휴대폰',
    8: '현금', 9: '복합', 24: '나중에결제', 23: '정기결제', 28: '삼성페이'
}


CONST_CLAIM_STATUS = {
    "CANCEL_REQUEST": "취소요청",
    "CANCEL_DONE": "취소완료",
    "CANCEL_REJECT": "취소철회",
    "RETURN_REQUEST": "반품요청",
    "RETURN_COLLECTING": "반품수거중",
    "RETURN_COLLECT_DONE": "반품수거완료",
    "RETURN_DONE": "반품완료",
    "RETURN_REJECT": "반품철회",
    "EXCHANGE_REQUEST": "교환요청",
    "EXCHANGE_COLLECTING": "교환수거중",
    "EXCHANGE_COLLECT_DONE": "교환수거완료",
    "EXCHANGE_DONE": "교환완료",
    "EXCHANGE_REJECT": "교환철회"
}

CONST_CANCEL_CLAIM_STATUS = {
    "CANCEL_REQUEST": "취소요청",
    "CANCEL_DONE": "취소완료",
    "CANCEL_REJECT": "취소철회",
}

CONST_RETURN_CLAIM_STATUS = {
    "RETURN_REQUEST": "반품요청",
    "RETURN_COLLECTING": "반품수거중",
    "RETURN_COLLECT_DONE": "반품수거완료",
    "RETURN_DONE": "반품완료",
    "RETURN_REJECT": "반품철회",
}

CONST_EXCHANGE_CLAIM_STATUS = {
    "EXCHANGE_REQUEST": "교환요청",
    "EXCHANGE_COLLECTING": "교환수거중",
    "EXCHANGE_COLLECT_DONE": "교환수거완료",
    "EXCHANGE_DONE": "교환완료",
    "EXCHANGE_REJECT": "교환철회"
}


CONST_ALL_STATUS = {
    "PAY_WAITING": "결제대기",
    "PAYED": "결제완료",
    "PLACE_HOLD": "배송보류",
    "PLACE": "배송대기",
    "DELIVERING": "배송중",
    "DELIVERED": "배송완료",
    "DECIDED": "구매확정",
    "DECIDED_REJECT": "구매확정 철회",
    "CANCEL_REQUEST": "취소요청",
    "CANCEL_DONE": "취소완료",
    "CANCEL_REJECT": "취소철회",
    "RETURN_REQUEST": "반품요청",
    "RETURN_COLLECTING": "반품수거중",
    "RETURN_COLLECT_DONE": "반품수거완료",
    "RETURN_DONE": "반품완료",
    "RETURN_REJECT": "반품철회",
    "EXCHANGE_REQUEST": "교환요청",
    "EXCHANGE_COLLECTING": "교환수거중",
    "EXCHANGE_COLLECT_DONE": "교환수거완료",
    "EXCHANGE_DONE": "교환완료",
    "EXCHANGE_REJECT": "교환철회",
    "PG_WAITING": "승인대기",
    "PG_FAILD": "승인실패",
    "TRASHBOX": "삭제",
    "OUT_OF_STOCK": "재고확인중",
    "BANK_CONFLICT": "동명이인입금",
    "STANDBY": "배송준비"
}

CONST_BASE_ORDER_STATUS_REVERSE = {
    'PAY_WAITING': 'N00',  # awaiting payment
    'PAYED': 'N10',  # order in progress
    'PLACE': 'N21',  # preparing for shipment
    'PLACE_HOLD': 'N22',  # shipment on hold
    'DELIVERING': 'N30',  # in transit
    'DELIVERED': 'N40',  # delivered
    'DECIDED': 'N50',  # purchase confirmed
    'DECIDED_REJECT': 'N51',
    'CANCEL_REQUEST': 'C00',  # cancellation requested
    'CANCEL_DONE': 'C40',  # canceled
    'CANCEL_REJECT': 'C11',  # cancellation request rejected - admin
    'RETURN_REQUEST': 'R00',  # return requested
    'RETURN_REJECT': 'R11',
    'RETURN_COLLECTING': 'R30',
    'RETURN_COLLECT_DONE': 'R31',
    'RETURN_DONE': 'R40',
    'EXCHANGE_REQUEST': 'E00',
    'EXCHANGE_COLLECTING': 'E30',
    'EXCHANGE_COLLECT_DONE': 'E31',
    'EXCHANGE_DONE': 'E40',
    'EXCHANGE_REJECT': 'E41'
}


CONST_BASE_ORDER_STATUS = {
    'N00': 'PAY_WAITING',  # awaiting payment
    'N10': 'PAYED',  # order in progress
    'N20': 'PLACE',  # preparing for shipment
    'N21': 'PLACE',  # awaiting shipment
    'N22': 'PLACE_HOLD',  # shipment on hold
    'N30': 'DELIVERING',  # in transit
    'N40': 'DELIVERED',  # delivered
    'N50': 'DECIDED',  # purchase confirmed
    'C00': 'CANCEL_REQUEST',  # cancellation requested
    'C10': 'CANCEL_DONE',  # cancellation accepted - admin
    'C11': 'CANCEL_REJECT',  # cancellation request rejected - admin C34: cancellation in progress – awaiting refund
    'C35': 'PLACE_HOLD',  # cancellation in progress – refund complete C36: cancellation in progress – refund on hold
    'C40': 'CANCEL_DONE',  # canceled
    'C41': 'CANCEL_REQUEST',  # canceled - awaiting refund
    # 'C42': 'canceled - refund request in progress',
    # 'C43': 'canceled - refund on hold',
    # 'C47': 'canceled before payment - customer',
    # 'C48': 'canceled before payment – auto-canceled',
    # 'C49': 'canceled before payment - admin',
    # 'R00': 'return requested',
    # 'R10': 'return accepted',
    # 'R11': 'return request rejected',
    # 'R12': 'return on hold',
    # 'R13': 'return accepted - picked up (automatic)',
    # 'R20': 'return collected',
    # 'R30': 'return in progress – awaiting pickup',
    # 'R31': 'return in progress – picked up',
    # 'R34': 'return in progress – awaiting refund',
    # 'R36': 'return in progress - refund on hold',
    # 'R40': 'returned - refunded',
    # 'R41': 'returned - awaiting refund',
    # 'R42': 'returned - refund request in progress',
    # 'R43': 'returned - refund on hold',
    # 'E00': 'exchange requested',
    # 'E10': 'exchange accepted',
    # 'N01': 'exchange accepted – exchanged items',
    # 'E11': 'exchange request rejected',
    # 'E12': 'exchange on hold',
    # 'E13': 'exchange accepted - picked up (automatic)',
    # 'E20': 'exchange postponed',
    # 'E30': 'exchange in progress - awaiting pickup',
    # 'E31': 'exchange in progress - picked up',
    # 'E32': 'exchange in progress - awaiting payment',
    # 'E33': 'exchange in progress - payment confirmed',
    # 'E34': 'exchange in progress – awaiting refund',
    # 'E35': 'exchange in progress – refund complete',
    # 'E36': 'exchange in progress – refund on hold',
    # 'E40': 'exchanged',
    # 'E41': 'exchanged - exchange undone',
    # 'E50': 'exchange undone - admin',
    # 'E51': 'exchange undone - customer',
}

CONST_BASE_PAYMENT_STATUS = {
    'F': 'PAYMENT_WAITING',  # Awaiting payment
    'M': 'PAYMENT_WAITING',  # Awaiting additional payment
    'T': 'PAY_WAITING',  # Payment confirmed (manually)
    'A': 'PAY_WAITING',  # Payment confirmed (automatically)
    'P': 'PAYED'  # Payment complete
}

CONST_BASE_PAYMENT_METHOD = {
    None: 0,
    'cash': 8,
    'card': 1,
    'cell': 7,
    'tcash': 2,
    'icash': 4,
    'credit': 6,
    'point': 3,
    'cod': 24,
}

CONST_BASE_PAYMENT_METHOD_REVERSE = {
    8: 'cash',  # Cash
    1: 'card',  # Credit Card
    7: 'cell',  # Mobile phone
    2: 'tcash',  # Deposit without bankbook (assuming similar to Bank Deposit)
    4: 'icash',  # Virtual account
    5: 'tcash',  # Account transfer
    6: 'credit',  # Deposit
    3: 'point',  # Savings (assuming similar to Bank Deposit)
    # 9: 'point',  # Compound (assuming similar to Points)
    # 23: 'card',  # Regular payment (assuming similar to Credit Card)
    24: 'cod',  # Paylayer (assuming similar to Credit Card)
    # 28: 'card',  # Samsung Pay (assuming similar to Credit Card)
    0: None,
}

CONST_PAYMENT_METHOD_ORDER_PAYMENTS = {
    "cash": 8,
    "daibiki": 24
}

CONST_PAYMENT_METHOD_ORDER_PAYMENTS_REVERSE = {
    8: 'cash',  # Cash
    24: 'daibiki',  # Credit Card
}

CONST_BASE_PAYMENT_METHOD_REVERSE_STRING_ENUM = {
    0: None,
    1: "Credit Card",
    2: "Bank Transfer",
    3: "Reward Points",
    4: "Virtual Account",
    5: "Account Transfer",
    6: "Deposit",
    7: "Mobile Phone",
    8: "Cash",
    9: "Mixed Payment",
    24: "Pay Later",
    10: "Alipay",
    12: "KakaoPay",
    13: "Paypal",
    15: "EContext",
    16: "Paypal(e)",
    17: "Payco",
    18: "Wechat",
    19: "Alipay(e)",
    20: "Eximbay",
    22: "TossPay",
    23: "Recurring Payment",
    26: "Post-payment",
    25: "NaverPay",
    27: "NaverPay (Recurring)",
    28: "SamsungPay",
}


CONST_BASE_PROCESS_STATUS = {
    "prepare": "PAYED",  # preparing for shipment
    "prepareproduct": "PLACE",  # order in progress
    "hold": "PLACE_HOLD",  # shipment on hold
    "unhold": "PLACE",  # removed from held off shipments
}

CONST_BASE_PROCESS_STATUS_REVERSE = {
    "PAYED": "prepare",  # preparing for shipment
    "PLACE": "prepareproduct",  # order in progress
    "PLACE_HOLD": "hold",  # shipment on hold
    # "PLACE": "unhold",  # removed from held off shipments
}

CONST_ORDER_SHIPMENT_STATUS = {
    "PAYED": "standby",  # preparing for shipment
    "PAY_WAITING": "standby",  # order in progress
    "PLACE_HOLD": "standby",  # shipment on hold
    "PLACE": "standby",  # removed from held off shipments
    "STANDBY": "standby",  # shipment ready
    "DELIVERING": "shipping",  # in transit
    "DELIVERED": "shipped",  # delivered
    "DECIDED": "shipped",  # purchase confirmed
}

CONST_ORDER_SHIPMENT_REVERSE_STATUS = {
    "standby": "PLACE",  # shipment ready
    "shipping": "DELIVERING",  # in transit
    "shipped": "DELIVERED"  # delivered
}


CONST_BASE_TOPIC_TYPE = {
    "cs_01": "1",  # shipping
    "cs_02": "3",  # product
    "cs_03": "1",  # payment
    "cs_04": "1",  # order cancellation
    "cs_05": "1",  # change in product to order
}

CONST_BASE_TOPIC_TYPE_REVERSE = {
    "1": "cs_05",  # shipping
    "3": "cs_02",  # product
}


CONST_MAPPING_CLAIM_REASON_TYPE = {
    "단순변심": "A",
    "배송지연": "B",
    "상품정보와 상이": "F",
    "상품불량": "K",
}


CONST_MAPPING_CLAIM_REASON_TYPE_REVERSE = {
    "A": "단순변심",  # change of mind
    "B": "배송지연",  # shipping delay
    # "J": "",  # shipping error
    # "C": "",  # unavailable shipping zone
    # "L": "",  # Export/Customs clearance issue
    # "D": "",  # bad packaging
    # "E": "",  # dissatisfied with product
    "F": "상품정보와 상이",  # product does not match the description
    "K": "상품불량",  # defective product
    # "G": "",  # dissatisfied with service
    # "H": "",  # out of stock
    # "I": "",  # others
}



CONST_MAPPING_CLAIM_REASON_TYPE_WM_CS_CANCEL = {
    "상품불량": "G",
    "단순변심": "A",
    "배송지연": "B",
}


CONST_MAPPING_CLAIM_REASON_TYPE_WM_CS_RETURN_EXCHANGE = {
    "상품불량": "G",
    "단순변심": "A",
    "배송지연": "B",
}


CONST_CANCEL_ORDER_STATUS = ("CANCEL_REQUEST", "CANCEL_DONE", "CANCEL_REJECT")

CONST_MAPPING_CANCEL_ORDER_STATUS = {
    "CANCEL_REQUEST": "canceling",
    "CANCEL_DONE": "canceled"
}


CONST_MAPPING_ORDER_CANCEL_REFUND_METHOD_CODE = {
    "T": "8",  # cash
    "F": "1",  # credit card
    "M": "3",  # points
    "G": "5",  # bank transfer
    "C": "7",  # carrier billing
    "D": "9",  # credits
    "Z": "26",  # collect on delivery (COD)
    "O": "",  # digital wallet balance
    "V": "",  # convenience store payment
    "J": "",  # affiliate gift certificates
    "K": "",  # affiliate points
    "I": "0"   # others
}

CONST_MAPPING_ORDER_SHIPPING_STATUS = {
    "PLACE_HOLD": "W",
    "PLACE": "F",
    "DELIVERING": "M",
    "DELIVERED": "T",
}

"""   payment_type
$_pay_type[1] = "Credit Card"
$_pay_type[2] = "Bank Transfer"
$_pay_type[3] = "Reward Points"
$_pay_type[4] = "Virtual Account"
$_pay_type[5] = "Account Transfer"
$_pay_type[6] = "Deposit"
$_pay_type[7] = "Mobile Phone"
$_pay_type[8] = "Cash"
$_pay_type[9] = "Mixed Payment"
$_pay_type[24] = "Pay Later"
$_pay_type[10] = "Alipay"
$_pay_type[12] = "KakaoPay"
$_pay_type[13] = "Paypal"
$_pay_type[15] = "EContext"
$_pay_type[16] = "Paypal(e)"
$_pay_type[17] = "Payco"
$_pay_type[18] = "Wechat"
$_pay_type[19] = "Alipay(e)"
$_pay_type[20] = "Eximbay"
$_pay_type[22] = "TossPay"
$_pay_type[23] = "Recurring Payment"
$_pay_type[26] = "Post-payment"
$_pay_type[25] = "NaverPay"
$_pay_type[27] = "NaverPay (Recurring)"
$_pay_type[28] = "SamsungPay"


order_payment type:
0 => 'Initial payment',
1 => 'Refund',
2 => 'Additional payment',
3 => 'Change',
4 => 'Restore'

order_payment stat:
1. Unapproved
2. Approved
3. Cancel/Restore
"""

CONST_MAPPING_REQUEST_UNDONE = {
    'CANCEL_REJECT': 'Cancellation',
    'EXCHANGE_REJECT': 'Exchange',
    'RETURN_REJECT': 'Return',
}

"""
CONST_MAPPING_STATUS_CODE_ORDER_ITEMS note:
N1 : 정상 (default value)
N2 : 교환상품
C1 : 입금전취소
C2 : 배송전취소
C3 : 반품
E1 : 교환
"""
CONST_MAPPING_STATUS_CODE_ORDER_ITEMS = {
    "CANCEL_REQUEST": "C2",
    "CANCEL_DONE": "C2",
    "RETURN_REQUEST": "C3",
    "RETURN_COLLECTING": "C3",
    "RETURN_COLLECT_DONE": "C3",
    "EXCHANGE_REQUEST": "E1",
    "EXCHANGE_COLLECTING": "E1",
    "EXCHANGE_COLLECT_DONE": "E1",
    "EXCHANGE_DONE": "E1",
}

CONST_DATE_TYPE_FILTERING = [
    "order_date",  # date1
    "pay_date",  # date2
    "shipbegin_date",  # date4
    "shipend_date",  # date5
    "place_date",  # date3
    "purchaseconfirmation_date",  # date6
]

CONST_MAPPING_DATE_TYPE_FILTERING = {
    "order_date": "date1",
    "pay_date": "date2",
    "place_date": "date3",
    "shipbegin_date": "date4",
    "shipend_date": "date5",
    "purchaseconfirmation_date": "date6",
}

CONST_DATE_TYPE_FILTERING_DOES_NOT_SUPPORT = [
    "cancel_date",
    "cancel_request_date",
    "cancel_accept_date",
    "cancel_complete_date",
    "exchange_request_date",
    "exchange_accept_date",
    "exchange_complete_date",
    "return_request_date",
    "return_accept_date",
    "return_complete_date",
]
