"""
// 적립
    $milage_title[0]="상품구매";
    $milage_title[1]="회원 가입";
    $milage_title[4]="가입 추천인";
    $milage_title[5]="가입 피추천인";
    $milage_title[2]="결제 금액 적립 이벤트";
    $milage_title[6]="상품평 등록";
    $milage_title[7]="설문 참여";
    $milage_title[3]="기타"; // 추가 타이틀 필수
    $milage_title[8]='사용적립금 복구';
    $milage_title[16]='첫 구매적립금';
    $milage_title[17]="가입 추천인(첫 구매)";
    $milage_title[18]="가입 피추천인(첫 구매)";
$milage_title[21]="주문 환불";

    // 사용
    $milage_title[11]="상품 구매";
    $milage_title[12]="주문 상태 변경";
    $milage_title[13]="주문 취소";
    $milage_title[14]="소셜 쿠폰 적립";
    $milage_title[15]="적립금만료";
    $milage_title[19]="가입 추천인(첫 구매 취소)";
    $milage_title[20]="가입 피추천인(첫 구매 취소)";

"""

CONSTANT_POINTS_MILAGE_TYPE_MAPPING = {
    # // increase
    "0": "P",
    "1": "N",
    "2": "P",
    "3": "AT",   # (make new code)
    "4": "G",
    "5": "R",
    "6": "AU",  # (make new code)
    "7": "AV",  # (make new code)
    "8": "S",
    "16": "AW",   # (make new code)
    "17": "AX",   # (make new code)
    "18": "W",
    "21": "B",

    # // decrease
    "11": "M",
    "12": "AY",  # (make new code)
    "13": "F",
    "14": "AZ",  # (make new code)
    "15": "AB",
    "19": "AC",  # (make new code)
    "20": "V"
}


"""
// 적립
$milage_title[0]="상품구매";
$milage_title[1]="회원 가입";
$milage_title[4]="가입 추천인";
$milage_title[5]="가입 피추천인";
$milage_title[2]="결제 금액 적립 이벤트";
$milage_title[6]="상품평 등록";
$milage_title[7]="설문 참여";
$milage_title[3]="기타"; // 추가 타이틀 필수
$milage_title[8]='사용적립금 복구';
$milage_title[16]='첫 구매적립금';
$milage_title[17]="가입 추천인(첫 구매)";
$milage_title[18]="가입 피추천인(첫 구매)";
$milage_title[21]="주문 환불";

// 사용
$milage_title[11]="상품 구매";
$milage_title[12]="주문 상태 변경";
$milage_title[13]="주문 취소";
$milage_title[14]="소셜 쿠폰 적립";
$milage_title[15]="적립금만료";
$milage_title[19]="가입 추천인(첫 구매 취소)";
$milage_title[20]="가입 피추천인(첫 구매 취소)";
"""


CONSTANT_CREDITS_MILAGE_TYPE_MAPPING = {
    "13": "A",
    "8": "B",
    "0": "C",
    "21": "E",
    "X": "G"
}

CONSTANT_CREDITS_MILAGE_TYPE_REVERSE_MAPPING = {
    "A": "13",
    "B": "8",
    "C": "0",
    "E": "21",
    "G": "X",
    "D": "3"
}
