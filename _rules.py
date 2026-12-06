# -*- coding: utf-8 -*-
"""
대출 규제 데이터와 계산 로직 (파이썬 쪽)

- 계산기(tool.html)는 이 파일의 데이터를 JSON으로 받아 브라우저에서 같은 규칙으로 계산합니다.
- 지역별·집값별 정적 페이지의 표는 아래 파이썬 함수로 미리 계산합니다.
규정이 바뀌면 이 파일만 고치고 `python3 _build.py` 를 실행하세요.
"""
import math

# ─────────────────────────────────────────────────────────────
# 지역
#  key      : 계산기·주소에 쓰는 영문 키
#  name     : 화면 표시 이름
#  group    : 선택 목록 묶음
#  area     : seoul / gyeonggi / incheon / local
#  reg_from : 규제지역(조정대상·투기과열) 지정 시작 월. "always" = 2025년 7월 이전부터, None = 비규제
#  bang     : 최우선변제 소액임차보증금(만원) — 정책대출 방공제에 사용
#  page     : 지역 안내 페이지 slug (같은 slug 를 쓰는 지역은 한 페이지에 묶음)
# ─────────────────────────────────────────────────────────────
SEOUL_OLD = ["강남구", "서초구", "송파구", "용산구"]
SEOUL_NEW = ["강동구", "강북구", "강서구", "관악구", "광진구", "구로구", "금천구", "노원구", "도봉구",
             "동대문구", "동작구", "마포구", "서대문구", "성동구", "성북구", "양천구", "영등포구",
             "은평구", "종로구", "중구", "중랑구"]

GG_REG_2510 = [  # 2025.10.16 지정
    ("gwacheon", "과천시", 4800), ("gwangmyeong", "광명시", 4800),
    ("bundang", "성남시 분당구", 4800), ("sujeong", "성남시 수정구", 4800), ("jungwon", "성남시 중원구", 4800),
    ("yeongtong", "수원시 영통구", 4800), ("jangan", "수원시 장안구", 4800), ("paldal", "수원시 팔달구", 4800),
    ("dongan", "안양시 동안구", 4800), ("suji", "용인시 수지구", 4800),
    ("uiwang", "의왕시", 4800), ("hanam", "하남시", 4800),
]
GG_REG_2607 = [  # 2026.7.1 지정
    ("dongtan", "화성시 동탄구", 4800), ("giheung", "용인시 기흥구", 4800), ("guri", "구리시", 4800),
]
GG_FREE = [
    ("goyang", "고양시", 4800), ("bucheon", "부천시", 4800), ("namyangju", "남양주시", 4800),
    ("uijeongbu", "의정부시", 4800), ("gimpo", "김포시", 4800), ("hwaseong", "화성시 (동탄구 외)", 4800),
    ("cheoin", "용인시 처인구", 4800), ("gwonseon", "수원시 권선구", 4800), ("manan", "안양시 만안구", 4800),
    ("gunpo", "군포시", 4800), ("siheung", "시흥시", 4800), ("ansan", "안산시", 2800),
    ("paju", "파주시", 2800), ("pyeongtaek", "평택시", 2800), ("icheon", "이천시", 2800),
    ("gwangju-gg", "광주시 (경기)", 2800), ("osan", "오산시", 2500), ("yangju", "양주시", 2500),
    ("gg-etc", "경기 그 밖의 시·군", 2500),
]
LOCAL = [
    ("busan", "부산", 2800), ("daegu", "대구", 2800), ("gwangju", "광주", 2800), ("daejeon", "대전", 2800),
    ("ulsan", "울산", 2800), ("sejong", "세종", 4800), ("gangwon", "강원", 2500), ("chungbuk", "충북", 2500),
    ("chungnam", "충남", 2500), ("jeonbuk", "전북", 2500), ("jeonnam", "전남", 2500), ("gyeongbuk", "경북", 2500),
    ("gyeongnam", "경남", 2500), ("jeju", "제주", 2500),
]

ROMAN = {"강남구": "gangnam", "서초구": "seocho", "송파구": "songpa", "용산구": "yongsan", "강동구": "gangdong",
         "강북구": "gangbuk", "강서구": "gangseo", "관악구": "gwanak", "광진구": "gwangjin", "구로구": "guro",
         "금천구": "geumcheon", "노원구": "nowon", "도봉구": "dobong", "동대문구": "dongdaemun", "동작구": "dongjak",
         "마포구": "mapo", "서대문구": "seodaemun", "성동구": "seongdong", "성북구": "seongbuk", "양천구": "yangcheon",
         "영등포구": "yeongdeungpo", "은평구": "eunpyeong", "종로구": "jongno", "중구": "junggu", "중랑구": "jungnang"}

REGIONS = []
for n in SEOUL_OLD:
    REGIONS.append(dict(key=ROMAN[n], name="서울 " + n, group="서울", area="seoul", reg_from="always", bang=5500, page="seoul"))
for n in SEOUL_NEW:
    REGIONS.append(dict(key=ROMAN[n], name="서울 " + n, group="서울", area="seoul", reg_from="2025-10", bang=5500, page="seoul"))
for k, n, b in GG_REG_2510:
    REGIONS.append(dict(key=k, name=n, group="경기 규제지역 (2025.10.16~)", area="gyeonggi", reg_from="2025-10", bang=b, page=k))
for k, n, b in GG_REG_2607:
    REGIONS.append(dict(key=k, name=n, group="경기 규제지역 (2026.7.1~)", area="gyeonggi", reg_from="2026-07", bang=b, page=k))
for k, n, b in GG_FREE:
    REGIONS.append(dict(key=k, name=n, group="경기 비규제지역", area="gyeonggi", reg_from=None, bang=b, page="gyeonggi"))
REGIONS.append(dict(key="incheon", name="인천", group="인천", area="incheon", reg_from=None, bang=4800, page="incheon"))
for k, n, b in LOCAL:
    REGIONS.append(dict(key=k, name=n, group="지방 (비수도권)", area="local", reg_from=None, bang=b, page=k))

BY_KEY = {r["key"]: r for r in REGIONS}

# ─────────────────────────────────────────────────────────────
# 규제 수치
# ─────────────────────────────────────────────────────────────
NOW = "2026-12"            # 정적 페이지 표를 계산하는 기준 월
MONTH_MIN, MONTH_MAX = "2025-07", "2027-06"

DSR_LIMIT = 0.40           # 은행권 DSR
CAP_TIERS = [(150000, 60000), (250000, 40000), (math.inf, 20000)]  # (시가 이하, 한도) 만원, 2025.10.16~
CAP_OLD = 60000            # 2025.6.28~10.15 일괄 6억
STRESS = {"capital_post": 3.0, "capital_pre": 1.5, "local": 0.75, "local_2027": 1.5}
# 고정기간/금리변동주기 비중이 30% 미만, 30~50% 미만, 50~70% 미만 순.
STRESS_RATIO_POST = {"mix": [0.8, 0.6, 0.4], "cyc": [0.4, 0.3, 0.2]}
STRESS_RATIO_PRE = {"mix": [0.6, 0.4, 0.2], "cyc": [0.3, 0.2, 0.1]}


def stress_ratio(rtype, period, years, stage3):
    if rtype == "fix" or (rtype in ("mix", "cyc") and period >= 5 and period * 10 >= years * 7):
        return 0.0
    if rtype == "var" or period < 5:
        return 1.0
    ratios = STRESS_RATIO_POST if stage3 else STRESS_RATIO_PRE
    band = 0 if period * 10 < years * 3 else 1 if period * 10 < years * 5 else 2
    return ratios[rtype][band]

MAX_YEARS_CAPITAL = 30

POLICY = {
    "didimdol": {
        "income": {"normal": 6000, "first": 7000, "kids2": 7000, "newlywed": 8500},
        "price": {"normal": 50000, "newlywed": 60000, "kids2": 60000, "single": 30000},
        "cap": {"normal": 20000, "first": 24000, "newlywed": 32000, "kids2": 32000, "single": 15000, "single_first": 20000},
        "asset": 51100, "dti": 60, "max_years": 30,
        "rate_base": [(2000, 2.85), (4000, 3.2), (7000, 3.55), (math.inf, 3.85)],
    },
    "newborn": {"income": 13000, "income_dual": 20000, "price": 90000, "cap": 40000, "asset": 51100,
                "dti": 60, "max_years": 30,
                "rate_base": [(2000, 1.8), (4000, 2.1), (6000, 2.4), (8500, 2.7), (10000, 3.0),
                              (13000, 3.3), (15000, 3.6), (math.inf, 4.2)]},
    "bogeum": {"income": {"normal": 7000, "newborn": 9000, "kid1": 9000, "newlywed": 8500, "kids2": 10000},
               "price": 60000, "cap": 36000, "cap_first": 42000, "cap_kids2": 40000, "dti": 60, "dti_reg": 50, "max_years": 50,
               "rate": {10: 5.00, 15: 5.10, 20: 5.15, 30: 5.20, 40: 5.25, 50: 5.30}, "reg_rate_add": 0.2},
    "term_add": {10: 0, 15: 0.1, 20: 0.2, 30: 0.3},
}


def is_capital(r):
    return r["area"] != "local"


def is_reg(r, ym):
    f = r["reg_from"]
    return f == "always" or (f is not None and ym >= f)


def annuity(budget_year, rate, years):
    m = budget_year / 12
    if m <= 0:
        return 0
    i, n = rate / 100 / 12, years * 12
    return m * (1 - (1 + i) ** -n) / i if i > 0 else m * n


def payment(amt, rate, years):
    i, n = rate / 100 / 12, years * 12
    if amt <= 0:
        return 0
    return amt * i / (1 - (1 + i) ** -n) if i > 0 else amt / n


def bank_ltv(r, buyer, ym=NOW):
    reg, cap_area, post = is_reg(r, ym), is_capital(r) or is_reg(r, ym), ym >= "2025-10"
    if buyer == "first":
        return 70 if cap_area else 80
    if buyer == "multi":
        return 0 if cap_area else 60
    return (40 if post else 50) if reg else 70


def bank_cap(r, price, ym=NOW):
    if not (is_capital(r) or is_reg(r, ym)):
        return math.inf
    if ym < "2025-10":
        return CAP_OLD
    for upto, cap in CAP_TIERS:
        if price <= upto:
            return cap


def bank(r, price, income, buyer="none", rate=4.0, years=40, debt=0, rtype="var", ym=NOW, period=5):
    """은행 주담대 최대 한도 (만원)"""
    cap_area = is_capital(r) or is_reg(r, ym)
    post = ym >= "2025-10"
    if cap_area:
        stress = STRESS["capital_post"] if post else STRESS["capital_pre"]
    else:
        stress = STRESS["local_2027"] if ym >= "2027-01" else STRESS["local"]
    yrs = min(years, MAX_YEARS_CAPITAL) if cap_area else years
    ratio = stress_ratio(rtype, period, yrs, (post and cap_area) or ym >= "2027-01")
    ltv = bank_ltv(r, buyer, ym)
    ltv_amt = price * ltv / 100
    cap = bank_cap(r, price, ym)
    dsr_amt = annuity(income * DSR_LIMIT - debt, rate + stress * ratio, yrs)
    fin = max(0, min(ltv_amt, cap, dsr_amt, price))
    return dict(final=fin, ltv=ltv, ltv_amt=ltv_amt, cap=cap, dsr_amt=dsr_amt, years=yrs,
                stress=stress * ratio, pay=payment(fin, rate, yrs))


def won(man):
    """만원 → '4억 3,200만원'"""
    man = max(0, round(man))
    e, rest = divmod(man, 10000)
    if not e:
        return f"{rest:,}만원"
    return f"{e}억" + (f" {rest:,}만" if rest else "") + "원"


def eok(man):
    v = man / 10000
    return (f"{v:.1f}".rstrip("0").rstrip(".")) + "억"
