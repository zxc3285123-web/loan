# -*- coding: utf-8 -*-
"""
대출 신호등 정적 사이트 빌더

사용법:  python3 _build.py
결과:    ./docs/ 아래에 사이트 전체가 생성됩니다.

밑줄(_)로 시작하는 파일은 원고·데이터·빌더입니다. 지우지 마세요.
  _config.py  사이트 이름·주소·애드센스 ID
  _rules.py   지역 목록, LTV·DSR·상한·정책대출 수치, 파이썬 계산 함수
  _calc.js    계산기 화면 동작 (브라우저)
  _posts.py   가이드 글 원고
"""
import json
import math
import os
import shutil
from datetime import date

import _config as C
import _rules as RU
import _posts as P

OUT = "docs"
TODAY = date.today().isoformat()
ROOT = C.SITE_URL.rstrip("/")
won, eok = RU.won, RU.eok

# ─────────────────────────────────────────────────────────────
# 공통 템플릿
# ─────────────────────────────────────────────────────────────
CSS = """
:root{
  --bg:#f3f6fa; --card:#ffffff; --ink:#1c2633; --muted:#5b6b7f;
  --line:#dbe3ee; --brand:#3a78c2; --brand-soft:#e5eef9; --brand-deep:#275b99;
  --go:#3aa76d; --warn:#e8a33d; --stop:#e05c5c; --stop-soft:#fdeceb; --warn-soft:#fdf3e2;
  --radius:18px; --shadow:0 2px 14px rgba(39,91,153,.07);
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);
  font-family:-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Pretendard","Noto Sans KR","Malgun Gothic",sans-serif;
  line-height:1.75;font-size:16px;word-break:keep-all}
a{color:var(--brand-deep);text-decoration:none}
a:hover{text-decoration:underline}
.wrap{max-width:820px;margin:0 auto;padding:0 16px}
.wrap.wide{max-width:1100px}
header.site{background:var(--card);border-bottom:1px solid var(--line);position:sticky;top:0;z-index:20}
header.site .wrap{display:flex;align-items:center;gap:14px;height:60px}
.logo{font-weight:800;font-size:18px;color:var(--ink);display:flex;align-items:center;gap:7px;white-space:nowrap}
.logo .dots{display:inline-flex;gap:3px}
.logo .dots i{width:8px;height:8px;border-radius:50%;display:block}
.logo .dots i:nth-child(1){background:var(--go)}
.logo .dots i:nth-child(2){background:var(--warn)}
.logo .dots i:nth-child(3){background:var(--stop)}
nav.site{margin-left:auto;display:flex;gap:14px;font-size:14px}
nav.site a{color:var(--muted);font-weight:600;white-space:nowrap}
main{padding:28px 0 56px}
h1{font-size:27px;line-height:1.35;margin:0 0 10px;letter-spacing:-.4px}
h2{font-size:20px;margin:34px 0 12px;letter-spacing:-.3px}
h3{font-size:17px;margin:24px 0 8px}
p{margin:0 0 14px}
.lead{color:var(--muted);font-size:16px;margin-bottom:22px}
.card{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);
  padding:20px;box-shadow:var(--shadow);margin-bottom:16px}
.grid{display:grid;gap:12px}
.grid>*{min-width:0}
.card td{white-space:normal}
@media(min-width:640px){.grid.two{grid-template-columns:1fr 1fr}.grid.three{grid-template-columns:1fr 1fr 1fr}}
.tbl{overflow-x:auto;margin:14px 0}
table{width:100%;border-collapse:collapse;font-size:15px}
th,td{border-bottom:1px solid var(--line);padding:9px 10px;text-align:left;white-space:nowrap}
th{background:var(--brand-soft);font-weight:700;color:var(--brand-deep)}
td:first-child,th:first-child{white-space:normal}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
.src{font-size:13px;color:var(--muted);margin-top:-6px}
.tip{background:var(--brand-soft);border-left:3px solid var(--brand);border-radius:0 10px 10px 0;
  padding:12px 14px;margin:16px 0;font-size:15px}
.warnbox{background:var(--warn-soft);border-left:3px solid var(--warn);border-radius:0 10px 10px 0;
  padding:12px 14px;margin:16px 0;font-size:15px}
.notice{background:var(--warn-soft);border:1px solid #f2dcb3;border-radius:12px;padding:12px 14px;font-size:14px;line-height:1.65;color:#5a4320;margin:14px 0}
.btn{display:inline-block;background:var(--brand);color:#fff;border:0;border-radius:12px;
  padding:12px 20px;font-weight:700;font-size:15px;cursor:pointer;font-family:inherit}
.btn:hover{background:var(--brand-deep);text-decoration:none;color:#fff}
.btn.ghost{background:var(--card);color:var(--brand-deep);border:1px solid var(--line)}
.chiplinks a{display:inline-block;border:1px solid var(--line);background:var(--card);border-radius:999px;
  padding:5px 12px;font-size:14px;margin:0 6px 8px 0;font-weight:600}
footer.site{border-top:1px solid var(--line);background:var(--card);padding:26px 0;font-size:13px;color:var(--muted)}
footer.site a{color:var(--muted)}
footer.site .links{display:flex;flex-wrap:wrap;gap:12px;margin-bottom:10px}
.badge{display:inline-block;background:var(--brand-soft);color:var(--brand-deep);
  border-radius:999px;padding:2px 10px;font-size:12px;font-weight:700;margin-right:5px}
.badge.stop{background:var(--stop-soft);color:var(--stop)}
.badge.go{background:#e6f5ec;color:#2b7f52}
ul,ol{padding-left:20px;margin:0 0 14px}
li{margin-bottom:5px}
.postlist{list-style:none;padding:0}
.postlist li{margin-bottom:12px}
.postlist a{font-weight:700;font-size:17px}
.postlist p{margin:2px 0 0;color:var(--muted);font-size:14px}
.disclaimer{font-size:13px;color:var(--muted);border-top:1px dashed var(--line);padding-top:14px;margin-top:26px}
.crumb{font-size:13px;color:var(--muted)}

/* ── 계산기 ── */
.calc{display:grid;grid-template-columns:minmax(0,340px) minmax(0,1fr);gap:20px;align-items:start}
@media(max-width:860px){.calc{grid-template-columns:minmax(0,1fr)}}
.panel{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:18px;box-shadow:var(--shadow);
  display:flex;flex-direction:column;gap:14px}
.field{display:flex;flex-direction:column;gap:5px}
.field label,.lbl{font-size:13px;font-weight:700;color:var(--muted)}
.panel input:not([type=checkbox]),.panel select{width:100%;padding:10px 11px;border:1px solid var(--line);border-radius:11px;
  font-size:16px;font-family:inherit;background:#fff;color:var(--ink)}
.panel input:focus,.panel select:focus{outline:2px solid var(--brand-soft);border-color:var(--brand)}
.unit{position:relative}.unit input{padding-right:46px!important;font-variant-numeric:tabular-nums}
.unit span{position:absolute;right:12px;top:50%;transform:translateY(-50%);color:var(--muted);font-size:13px}
.hint{font-size:12.5px;color:var(--muted)}
.row2{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.seg{display:flex;flex-wrap:wrap;gap:6px}
.seg button{font:inherit;font-size:13px;border:1px solid var(--line);background:#fff;color:var(--ink);border-radius:999px;padding:6px 12px;cursor:pointer}
.seg button[aria-pressed="true"]{background:var(--brand);border-color:var(--brand);color:#fff}
.chk{display:flex;align-items:center;gap:8px;font-size:14px;padding:4px 0;cursor:pointer;color:var(--ink)!important;font-weight:500!important}
.chk input{accent-color:var(--brand);width:16px;height:16px}
.chk:has(input:disabled){color:var(--muted)!important;cursor:default}
.result{display:flex;flex-direction:column;gap:16px;min-width:0}
.hero{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:20px;box-shadow:var(--shadow)}
.tags{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px}
.tag{font-size:12px;padding:3px 9px;border-radius:999px;background:var(--brand-soft);color:var(--brand-deep);font-weight:700}
.tag.w{background:var(--warn-soft);color:#a8670f}
.big{font-size:clamp(32px,6vw,44px);font-weight:800;letter-spacing:-.02em;line-height:1.15;font-variant-numeric:tabular-nums;color:var(--brand-deep)}
.sub{color:var(--muted);margin-top:6px;font-size:14.5px}
.kv{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:16px;padding-top:14px;border-top:1px solid var(--line)}
@media(max-width:520px){.kv{grid-template-columns:1fr 1fr}}
.kv b{display:block;font-size:17px;font-variant-numeric:tabular-nums}
.kv span{font-size:12.5px;color:var(--muted)}
.gates{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
@media(max-width:600px){.gates{grid-template-columns:1fr}}
.gate{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:13px 15px}
.gate.bind{border-color:var(--warn);box-shadow:inset 0 3px 0 var(--warn)}
.gate h3{margin:0;font-size:13px;color:var(--muted)}
.gate .v{font-size:20px;font-weight:800;margin:3px 0;font-variant-numeric:tabular-nums}
.gate p{margin:0;font-size:12.5px;color:var(--muted)}
.box{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:18px;box-shadow:var(--shadow)}
.box h2{font-size:16px;margin:0 0 2px}
.box .hint{margin:0 0 12px}
.pol{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
@media(max-width:1000px){.pol{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:520px){.pol{grid-template-columns:1fr}}
.pc{border:1px solid var(--line);border-radius:14px;padding:13px 15px;display:flex;flex-direction:column;gap:7px;background:#fff}
.pc.best{border-color:var(--go);box-shadow:inset 0 3px 0 var(--go)}
.pc.off{background:#fafbfd}
.pc .top{display:flex;justify-content:space-between;align-items:center;gap:8px}
.pc h3{margin:0;font-size:14px}
.pill{font-size:11.5px;font-weight:700;padding:2px 8px;border-radius:999px;white-space:nowrap;background:#e6f5ec;color:#2b7f52}
.pill.no{background:var(--stop-soft);color:var(--stop)}
.pc .amt{font-size:20px;font-weight:800;font-variant-numeric:tabular-nums}
.pc dl{margin:0;display:grid;grid-template-columns:auto 1fr;gap:2px 10px;font-size:12.5px}
.pc dt{color:var(--muted)}.pc dd{margin:0;text-align:right;font-variant-numeric:tabular-nums}
.pc ul{margin:0;padding-left:16px;font-size:12.5px;color:var(--stop)}
.pc .why{font-size:12px;color:var(--muted);margin:0}
.pc .area{font-size:12px;margin:0;padding-top:6px;border-top:1px dashed var(--line);display:flex;justify-content:space-between;gap:8px}
.pc .area b{color:#2b7f52}.pc .area b.no{color:var(--stop)}.pc .area span{color:var(--muted)}
.bars{overflow-x:auto}
.barsin{display:flex;align-items:flex-end;gap:4px;height:160px;min-width:560px;padding-top:18px;border-bottom:1px solid var(--line)}
.b{flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;height:100%;cursor:pointer;border:0;background:none;padding:0;position:relative}
.b i{display:block;width:100%;background:#bcd3ee;border-radius:3px 3px 0 0;min-height:2px}
.b.est i{background:repeating-linear-gradient(135deg,#bcd3ee 0 4px,transparent 4px 7px);border:1px solid #bcd3ee}
.b.on i{background:var(--brand)}
.b.on::before{content:attr(data-v);position:absolute;top:-2px;font-size:11px;white-space:nowrap;color:var(--brand-deep);font-weight:800}
.axis{display:flex;gap:4px;min-width:560px;margin-top:5px}
.axis span{flex:1;text-align:center;font-size:10.5px;color:var(--muted)}
.legend{display:flex;flex-wrap:wrap;gap:14px;margin-top:10px;font-size:12px;color:var(--muted)}
.legend i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;vertical-align:-1px;background:#bcd3ee}
.legend .o{background:var(--brand)}
.legend .e{background:repeating-linear-gradient(135deg,#bcd3ee 0 3px,transparent 3px 5px);border:1px solid #bcd3ee}
"""

NOTICE = ('<div class="notice"><strong>참고용 금액입니다.</strong> 이 금액은 금융위원회·국토교통부가 정한 대출 규정'
          '(LTV, DSR, 수도권 대출 금액 상한, 정책대출 요건)에 입력하신 조건을 넣어 계산한 추정치입니다. '
          '실제 대출 가능 금액은 은행의 담보 평가, 신용 심사, 소득 인정 방식, 상품 조건에 따라 달라질 수 있습니다. '
          '<strong>정확한 금액은 대출받을 은행에서 꼭 확인하세요.</strong></div>')

ADS = ""
if C.ADSENSE_CLIENT:
    ADS = ('<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client='
           + C.ADSENSE_CLIENT + '" crossorigin="anonymous"></script>')

FAVICON = ("data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'>"
           "<rect width='32' height='32' rx='8' fill='%233a78c2'/><circle cx='16' cy='9' r='3.4' fill='%233aa76d'/>"
           "<circle cx='16' cy='16' r='3.4' fill='%23e8a33d'/><circle cx='16' cy='23' r='3.4' fill='%23e05c5c'/></svg>")


def page(title, desc, body, canonical, extra_head="", extra_js="", wide=False, robots="index,follow"):
    full_title = title if title == C.SITE_NAME else f"{title} | {C.SITE_NAME}"
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{full_title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:title" content="{full_title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<meta property="og:site_name" content="{C.SITE_NAME}">
<meta name="robots" content="{robots}">
<link rel="icon" href="{FAVICON}">
<style>{CSS}</style>
{ADS}
{extra_head}
</head>
<body>
<header class="site"><div class="wrap{' wide' if wide else ''}">
  <a class="logo" href="{ROOT}/"><span class="dots"><i></i><i></i><i></i></span>{C.SITE_NAME}</a>
  <nav class="site">
    <a href="{ROOT}/tool.html">계산기</a>
    <a href="{ROOT}/region.html">지역별</a>
    <a href="{ROOT}/guide.html">가이드</a>
  </nav>
</div></header>
<main><div class="wrap{' wide' if wide else ''}">
{body}
</div></main>
<footer class="site"><div class="wrap{' wide' if wide else ''}">
  <div class="links">
    <a href="{ROOT}/about.html">사이트 소개</a>
    <a href="{ROOT}/price.html">집값별 한도</a>
    <a href="{ROOT}/privacy.html">개인정보처리방침</a>
    <a href="{ROOT}/terms.html">이용약관</a>
    <a href="{ROOT}/contact.html">문의</a>
  </div>
  <div>© {date.today().year} {C.OPERATOR}. 계산 결과는 {C.RULES_ASOF} 규정 기준 참고용 추정치이며 실제 대출 승인 금액과 다를 수 있습니다.
  최종 한도는 금융회사 심사로 정해집니다.</div>
</div></footer>
{extra_js}
</body>
</html>"""


def write(path, content):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full) or OUT, exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)


def table(head, rows, num_from=1):
    th = "".join(f'<th class="{"num" if i >= num_from else ""}">{h}</th>' for i, h in enumerate(head))
    trs = "".join("<tr>" + "".join(f'<td class="{"num" if i >= num_from else ""}">{c}</td>' for i, c in enumerate(r)) + "</tr>"
                  for r in rows)
    return f'<div class="tbl"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'


# ─────────────────────────────────────────────────────────────
# 계산기
# ─────────────────────────────────────────────────────────────
def data_json():
    def clean(v):
        if isinstance(v, float) and math.isinf(v):
            return None
        if isinstance(v, dict):
            return {str(k): clean(x) for k, x in v.items()}
        if isinstance(v, (list, tuple)):
            return [clean(x) for x in v]
        return v
    d = dict(regions=RU.REGIONS, policy=RU.POLICY, stress=RU.STRESS, ratio_post=RU.STRESS_RATIO_POST,
             ratio_pre=RU.STRESS_RATIO_PRE, dsr=RU.DSR_LIMIT, cap_old=RU.CAP_OLD,
             max_years_capital=RU.MAX_YEARS_CAPITAL, now=RU.NOW, month_min=RU.MONTH_MIN, month_max=RU.MONTH_MAX)
    return json.dumps(clean(d), ensure_ascii=False, separators=(",", ":"))


def calc_html():
    with open("_calc.js", encoding="utf-8") as f:
        js = f.read()
    form = f"""
<div class="calc">
  <form class="panel" onsubmit="return false">
    <div class="field">
      <label for="region">주택 소재지</label>
      <select id="region"></select>
      <div class="hint" id="regionHint"></div>
      <label class="chk"><input type="checkbox" id="eup"> 읍·면 지역 (도시지역 아님)</label>
    </div>
    <div class="field">
      <label for="price">주택 가격 (KB시세·감정가)</label>
      <div class="unit"><input id="price" inputmode="numeric" value="90,000"><span>만원</span></div>
      <div class="hint" id="priceHint"></div>
    </div>
    <div class="field">
      <label for="month">대출 실행 월</label>
      <input id="month" type="month" min="{RU.MONTH_MIN}" max="{RU.MONTH_MAX}" value="{RU.NOW}">
    </div>
    <div class="field">
      <span class="lbl" id="buyerLbl">대출 받는 사람</span>
      <div class="seg" role="group" aria-labelledby="buyerLbl" id="buyer">
        <button type="button" data-v="first" aria-pressed="false">생애최초</button>
        <button type="button" data-v="none" aria-pressed="true">무주택</button>
        <button type="button" data-v="one" aria-pressed="false">처분조건부 1주택</button>
        <button type="button" data-v="multi" aria-pressed="false">유주택(추가 구입)</button>
      </div>
    </div>
    <div class="row2">
      <div class="field">
        <label for="area">전용면적 (㎡)</label>
        <div class="unit"><input id="area" inputmode="decimal" value="84"><span>㎡</span></div>
        <div class="hint" id="areaHint"></div>
      </div>
      <div class="field">
        <label for="hh">가구 유형</label>
        <select id="hh">
          <option value="normal">일반</option>
          <option value="newlywed">신혼 (혼인 7년 내)</option>
          <option value="kid1">미성년 자녀 1명</option>
          <option value="kids2">미성년 자녀 2명 이상</option>
          <option value="newborn">2년 내 출산·입양</option>
          <option value="single">단독세대주 (만30세+)</option>
        </select>
      </div>
    </div>
    <div class="row2">
      <div class="field">
        <label for="income">연소득 (부부합산)</label>
        <div class="unit"><input id="income" inputmode="numeric" value="7,000"><span>만원</span></div>
      </div>
      <div class="field">
        <label for="asset">순자산 (부부합산)</label>
        <div class="unit"><input id="asset" inputmode="numeric" value="30,000"><span>만원</span></div>
      </div>
    </div>
    <div class="row2">
      <div class="field">
        <label for="debt">기존 대출 연 원리금</label>
        <div class="unit"><input id="debt" inputmode="numeric" value="0"><span>만원</span></div>
      </div>
      <div class="field">
        <span class="lbl">맞벌이</span>
        <label class="chk"><input type="checkbox" id="dual"> 부부 모두 소득 있음</label>
      </div>
    </div>
    <div class="row2">
      <div class="field">
        <label for="rate">은행 대출 금리</label>
        <div class="unit"><input id="rate" inputmode="decimal" value="4.0"><span>%</span></div>
      </div>
      <div class="field">
        <label for="years">만기</label>
        <select id="years"><option>10</option><option>15</option><option>20</option><option>30</option><option selected>40</option><option>50</option></select>
      </div>
    </div>
    <div class="field">
      <span class="lbl" id="typeLbl">금리 유형</span>
      <div class="seg" role="group" aria-labelledby="typeLbl" id="rtype">
        <button type="button" data-v="var" aria-pressed="true">변동</button>
        <button type="button" data-v="mix" aria-pressed="false">혼합형</button>
        <button type="button" data-v="cyc" aria-pressed="false">주기형</button>
        <button type="button" data-v="fix" aria-pressed="false">순수고정</button>
      </div>
    </div>
    <div class="field" id="fixedPeriodField" hidden>
      <label for="fixedPeriod">혼합형 고정기간 · 주기형 금리변동주기</label>
      <div class="unit"><input type="number" id="fixedPeriod" min="1" max="50" value="5"><span>년</span></div>
      <p class="hint">고정기간 또는 변동주기가 전체 만기에서 차지하는 비중에 따라 스트레스 금리가 달라집니다.</p>
    </div>
  </form>

  <section class="result" aria-live="polite">
    <div class="hero">
      <div class="tags" id="tags"></div>
      <div class="lbl">은행 주담대 최대 한도 (추정)</div>
      <div class="big" id="final">-</div>
      <div class="sub" id="why"></div>
      <div class="kv">
        <div><b id="cash">-</b><span>필요 자기자금</span></div>
        <div><b id="pay">-</b><span>월 상환액 (원리금균등)</span></div>
        <div><b id="stress">-</b><span>DSR 심사 금리</span></div>
      </div>
      {NOTICE}
    </div>
    <div class="gates">
      <div class="gate" id="g1"><h3>① LTV 한도</h3><div class="v" id="v1">-</div><p id="p1"></p></div>
      <div class="gate" id="g2"><h3>② 금액 상한</h3><div class="v" id="v2">-</div><p id="p2"></p></div>
      <div class="gate" id="g3"><h3>③ DSR 40% 한도</h3><div class="v" id="v3">-</div><p id="p3"></p></div>
    </div>
    <div class="box">
      <h2>정부 정책대출과 비교</h2>
      <p class="hint">정책대출은 DTI와 상품별 한도를 적용합니다. 디딤돌과 보금자리론은 각각 요건을 충족하고 잔여 한도가 있으면 함께 이용할 수 있습니다. 보금자리론 금리는 2026년 12월 아낌e 기준이며, 40·50년 만기는 나이·신혼 등 별도 요건이 있습니다.</p>
      <div class="pol" id="pol"></div>
    </div>
    <div class="box">
      <h2>같은 조건, 대출 실행 월별 한도</h2>
      <p class="hint">막대를 누르면 그 달 기준으로 다시 계산합니다.</p>
      <div class="bars"><div class="barsin" id="bars"></div><div class="axis" id="axis"></div></div>
      <div class="legend"><span><i class="o"></i>선택한 달</span><span><i></i>시행 중·지난 규정</span></div>
    </div>
  </section>
</div>"""
    script = f"<script>window.LOAN_DATA={data_json()};</script>\n<script>{js}</script>"
    return form, script


def build_tool():
    form, script = calc_html()
    regions_links = " ".join(f'<a href="{ROOT}/region/{s}.html">{n}</a>' for s, n in region_page_list()[:12])
    body = f"""
<h1>주택담보대출 한도 계산기</h1>
<p class="lead">지역·집값·소득을 넣으면 LTV, 수도권·규제지역 금액 상한, 스트레스 DSR 세 가지 한도를 모두 계산해 가장 낮은 금액을 보여 줍니다.
디딤돌·신생아 특례·보금자리론 자격과 한도도 함께 비교합니다. {C.RULES_ASOF} 규정 기준입니다.</p>
{form}
<h2>계산 방법</h2>
<ol>
<li><strong>LTV 한도</strong> — 집값 × 담보인정비율. 규제지역 무주택자 40%, 비규제지역 70%, 생애최초 70%(지방 80%), 수도권·규제지역 추가 구입 0%.</li>
<li><strong>금액 상한</strong> — 수도권·규제지역 주택구입 주담대는 시가 15억 이하 6억, 25억 이하 4억, 25억 초과 2억.</li>
<li><strong>DSR 40% 한도</strong> — 연소득의 40%에서 기존 대출 원리금을 뺀 금액으로 갚을 수 있는 최대 대출. 실제 금리에 스트레스 금리(수도권·규제 3.0%, 지방 0.75%)를 더해 계산합니다.</li>
</ol>
<p>세 금액 중 가장 작은 값이 최종 한도입니다. 자세한 설명은 <a href="{ROOT}/guide/final-limit.html">주담대 최종 한도는 이렇게 정해집니다</a>를 참고하세요.</p>
<h2>지역별 규제 한눈에 보기</h2>
<p class="chiplinks">{regions_links} <a href="{ROOT}/region.html">전체 지역 →</a></p>
<div class="disclaimer">
계산 결과는 {C.RULES_ASOF} 공개된 금융위원회·국토교통부 발표와 은행연합회 공시를 바탕으로 한 참고용 추정치입니다.
실제 한도는 금융회사의 담보 평가, 방공제, 신용 심사에 따라 더 낮을 수 있습니다. 정책대출 금리는 소득·만기별 추정치이며 우대금리는 빠져 있습니다.
</div>
"""
    write("tool.html", page("주택담보대출 한도 계산기",
                            "지역·집값·소득으로 LTV·수도권 6억 상한·스트레스 DSR을 적용한 주담대 한도와 디딤돌·보금자리론 자격을 계산합니다.",
                            body, ROOT + "/tool.html", extra_js=script, wide=True))


def build_embed():
    form, script = calc_html()
    html = f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>주담대 한도 계산기 | {C.SITE_NAME}</title><meta name="robots" content="noindex,follow">
<link rel="canonical" href="{ROOT}/tool.html"><style>{CSS} body{{padding:12px}}</style></head>
<body>{form}
<p style="font-size:12px;color:var(--muted);margin-top:12px">제공: <a href="{ROOT}/tool.html" target="_blank" rel="noopener">{C.SITE_NAME}</a> · {C.RULES_ASOF} 규정 기준 참고용 추정치</p>
{script}</body></html>"""
    write("embed.html", html)


# ─────────────────────────────────────────────────────────────
# 홈
# ─────────────────────────────────────────────────────────────
def build_index():
    seoul = RU.BY_KEY["mapo"]
    ex = RU.bank(seoul, 90000, 7000)
    ex_old = RU.bank(seoul, 90000, 7000, ym="2025-09")
    posts = "".join(f'<li><a href="{ROOT}/guide/{p["slug"]}.html">{p["title"]}</a><p>{p["desc"]}</p></li>' for p in P.POSTS[:6])
    prices = " ".join(f'<a href="{ROOT}/price/{v//10000}eok.html">{eok(v)}</a>' for v in PRICE_POINTS)
    body = f"""
<h1>내 집 살 때 대출, 얼마까지 나올까요?</h1>
<p class="lead">{C.SITE_DESC}</p>

<div class="card" style="text-align:center;background:linear-gradient(180deg,var(--brand-soft),#fff)">
  <p style="margin-bottom:14px"><strong>LTV · 6억/4억/2억 상한 · 스트레스 DSR · 정책대출</strong>을 한 화면에서 비교하세요.</p>
  <a class="btn" href="{ROOT}/tool.html">대출 한도 계산하기</a>
</div>

<h2>예시: 서울 9억 아파트, 무주택, 연소득 7천만원</h2>
<div class="grid three">
  <div class="card"><span class="badge">LTV 40%</span><p style="margin:8px 0 0;font-size:20px;font-weight:800">{won(ex['ltv_amt'])}</p></div>
  <div class="card"><span class="badge">금액 상한</span><p style="margin:8px 0 0;font-size:20px;font-weight:800">{won(ex['cap'])}</p></div>
  <div class="card"><span class="badge stop">DSR (최종)</span><p style="margin:8px 0 0;font-size:20px;font-weight:800">{won(ex['dsr_amt'])}</p></div>
</div>
<p>세 한도 중 가장 낮은 <strong>{won(ex['final'])}</strong>이 최종 한도입니다(금리 4%, 변동금리, 30년).
10·15 대책 전인 2025년 9월이었다면 <strong>{won(ex_old['final'])}</strong>까지 받을 수 있었습니다.</p>
{NOTICE}

<h2>이 계산기가 다른 점</h2>
<div class="grid two">
  <div class="card"><span class="badge">대출 실행 월</span>
    <p style="margin:8px 0 0">6·27, 10·15 대책과 2026년 7월 규제지역 추가 지정까지 <strong>달마다 바뀐 규정</strong>을 그대로 적용합니다. 같은 조건으로 월별 한도 변화를 그래프로 보여 줍니다.</p></div>
  <div class="card"><span class="badge">동 단위 규제지역</span>
    <p style="margin:8px 0 0">서울 25개 구, 경기 규제지역 15곳과 비규제 시·군을 따로 고릅니다. 같은 수원이라도 영통구와 권선구는 결과가 다릅니다.</p></div>
  <div class="card"><span class="badge">스트레스 DSR</span>
    <p style="margin:8px 0 0">수도권·규제지역 3.0%, 지방 0.75%를 금리 유형(변동·혼합·주기·고정)별 반영 비율까지 계산합니다.</p></div>
  <div class="card"><span class="badge">정책대출 비교</span>
    <p style="margin:8px 0 0">디딤돌·신생아 특례·보금자리론의 소득·집값·<strong>전용면적 85㎡</strong>·순자산 요건을 판정하고 은행 대출과 한도를 나란히 보여 줍니다.</p></div>
</div>

<h2>집값별 대출 한도</h2>
<p class="chiplinks">{prices}</p>

<h2>지역별 규제 현황</h2>
<p class="chiplinks">{" ".join(f'<a href="{ROOT}/region/{s}.html">{n}</a>' for s, n in region_page_list())}</p>

<h2>알아 두면 좋은 글</h2>
<ul class="postlist">{posts}</ul>
<p><a href="{ROOT}/guide.html">가이드 전체 보기 →</a></p>

<div class="disclaimer">
이 사이트의 계산 결과는 {C.RULES_ASOF} 공개된 규정을 바탕으로 한 <strong>참고용 추정치</strong>입니다.
실제 대출 한도와 금리는 금융회사 심사로 정해지며, 정책대출은
<a href="https://enhuf.molit.go.kr" target="_blank" rel="noopener">기금e든든</a>,
<a href="https://www.hf.go.kr" target="_blank" rel="noopener">한국주택금융공사</a>에서 확인하세요.
</div>
"""
    write("index.html", page(C.SITE_NAME, C.SITE_DESC, body, ROOT + "/"))


# ─────────────────────────────────────────────────────────────
# 지역별 페이지
# ─────────────────────────────────────────────────────────────
def region_page_list():
    seen, out = set(), []
    for r in RU.REGIONS:
        if r["page"] in seen:
            continue
        seen.add(r["page"])
        name = {"seoul": "서울", "gyeonggi": "경기 비규제지역", "incheon": "인천"}.get(r["page"], r["name"])
        out.append((r["page"], name))
    return out


def reg_label(r):
    f = r["reg_from"]
    if f == "always":
        return "규제지역 (2025년 이전부터)"
    if f == "2025-10":
        return "규제지역 (2025.10.16 지정)"
    if f == "2026-07":
        return "규제지역 (2026.7.1 지정)"
    return "비규제지역"


def price_points_for(r):
    if r["area"] == "seoul":
        return [60000, 90000, 120000, 150000, 200000, 300000]
    if RU.is_reg(r, RU.NOW):
        return [50000, 70000, 90000, 120000, 160000]
    if RU.is_capital(r):
        return [30000, 50000, 70000, 90000]
    return [20000, 30000, 50000, 70000]


def region_rules_block(r):
    reg, cap_area = RU.is_reg(r, RU.NOW), RU.is_capital(r) or RU.is_reg(r, RU.NOW)
    ltv_rows = [["무주택", f'{RU.bank_ltv(r, "none")}%'], ["처분조건부 1주택", f'{RU.bank_ltv(r, "one")}%'],
                ["생애최초", f'{RU.bank_ltv(r, "first")}%'],
                ["유주택 추가 구입", f'{RU.bank_ltv(r, "multi")}%' + (" (대출 불가)" if cap_area else "")]]
    stress = RU.STRESS["capital_post"] if cap_area else RU.STRESS["local"]
    cap = "시가 15억 이하 6억 · 25억 이하 4억 · 25억 초과 2억" if cap_area else "없음 (LTV·DSR로만 결정)"
    return f"""
<div class="grid two">
<div class="card">
  <span class="badge {'stop' if reg else 'go'}">{reg_label(r)}</span>
  <h3 style="margin-top:12px">LTV (주택구입 목적 주담대)</h3>
  {table(["대출 받는 사람", "LTV"], ltv_rows)}
</div>
<div class="card">
  <h3 style="margin-top:0">그 밖의 규제</h3>
  {table(["항목", "내용"], [
      ["금액 상한", cap],
      ["스트레스 금리 (변동)", f"{stress}%"],
      ["최장 만기", "30년" if cap_area else "제한 없음 (은행 상품 기준)"],
      ["전입 의무", "6개월 이내" if cap_area else "없음"],
      ["정책대출 방공제", f"{r['bang']:,}만원" if cap_area else "통상 미적용"],
  ], num_from=9)}
</div>
</div>"""


def region_example_table(r):
    rows = []
    for pr in price_points_for(r):
        cells = [eok(pr)]
        for inc in (5000, 7000, 10000):
            cells.append(won(RU.bank(r, pr, inc)["final"]))
        cells.append(won(RU.bank(r, pr, 7000, buyer="first")["final"]))
        rows.append(cells)
    return table(["집값", "연소득 5천 (무주택)", "7천 (무주택)", "1억 (무주택)", "7천 (생애최초)"], rows)


def policy_fit_rows(prices):
    rows = []
    for pr in prices:
        d = "가능" if pr <= 50000 else ("신혼·2자녀만" if pr <= 60000 else "불가")
        b = "가능" if pr <= 60000 else "불가"
        n = "가능" if pr <= 90000 else "불가"
        rows.append([eok(pr), d, n, b])
    return rows


def build_regions():
    pages = {}
    for r in RU.REGIONS:
        pages.setdefault(r["page"], []).append(r)
    listing = []
    for slug, rs in pages.items():
        r = rs[0]
        multi = len(rs) > 1
        name = {"seoul": "서울", "gyeonggi": "경기 비규제지역", "incheon": "인천"}.get(slug, r["name"])
        reg_now = RU.is_reg(r, RU.NOW)
        if slug == "seoul":
            intro = ("서울은 2025년 10월 16일부터 25개 구 전체가 조정대상지역·투기과열지구입니다. "
                     "강남·서초·송파·용산 4개 구는 그 이전부터 규제지역이었습니다. 구에 상관없이 대출 규제는 같습니다.")
            members = table(["구", "지정 시점"], [[x["name"].replace("서울 ", ""),
                                                  "2025년 이전" if x["reg_from"] == "always" else "2025.10.16"] for x in rs], num_from=9)
        elif slug == "gyeonggi":
            intro = ("아래 경기 시·군은 규제지역이 아니지만 수도권이라 6억·4억·2억 금액 상한, 스트레스 금리 3.0%, "
                     "30년 만기 제한, 6개월 전입 의무가 적용됩니다. LTV는 무주택자 70%입니다.")
            members = table(["시·군", "정책대출 방공제"], [[x["name"], f'{x["bang"]:,}만원'] for x in rs], num_from=9)
        elif r["area"] == "local":
            intro = (f"{name}은(는) 비수도권 비규제지역입니다. 수도권 금액 상한이 없고 스트레스 금리도 0.75%로 낮아, "
                     "같은 소득이면 수도권보다 대출이 더 많이 나옵니다. 생애최초는 LTV 80%까지 받을 수 있습니다.")
            members = ""
        elif reg_now:
            when = "2026년 7월 1일" if r["reg_from"] == "2026-07" else "2025년 10월 16일"
            intro = (f"{name}은(는) {when}부터 조정대상지역·투기과열지구입니다. 무주택자 LTV가 70%에서 40%로 낮아졌고, "
                     "수도권 금액 상한과 스트레스 금리 3.0%가 적용됩니다.")
            members = ""
        else:
            intro = (f"{name}은(는) 수도권 비규제지역입니다. LTV는 70%지만 수도권이라 금액 상한과 스트레스 금리 3.0%가 적용됩니다.")
            members = ""
        change = ""
        if r["reg_from"] in ("2025-10", "2026-07"):
            before = "2025-09" if r["reg_from"] == "2025-10" else "2026-06"
            a, b = RU.bank(r, 90000 if r["area"] == "seoul" else 70000, 7000, ym=before), RU.bank(r, 90000 if r["area"] == "seoul" else 70000, 7000)
            pv = 90000 if r["area"] == "seoul" else 70000
            change = (f'<div class="warnbox">규제지역 지정 전후 비교 — 집값 {eok(pv)}, 무주택, 연소득 7천만원 기준 한도가 '
                      f'<strong>{won(a["final"])}</strong>에서 <strong>{won(b["final"])}</strong>로 바뀌었습니다.</div>')
        prices = price_points_for(r)
        body = f"""
<p class="crumb"><a href="{ROOT}/region.html">지역별 규제</a> › {name}</p>
<h1>{name} 주택담보대출 한도 ({C.RULES_ASOF} 기준)</h1>
<p class="lead">{intro}</p>
{region_rules_block(r)}
{members}
{change}
<h2>집값·소득별 은행 주담대 한도</h2>
<p>금리 4%, 변동금리, 40년(수도권은 30년으로 제한), 기존 대출 없음 기준입니다.</p>
{region_example_table(r)}
<p class="src">세 가지 한도(LTV·금액 상한·DSR) 중 가장 낮은 값. 실제 한도는 은행 심사에 따라 더 낮을 수 있습니다.</p>
{NOTICE}
<h2>정책대출 이용 가능 여부 (집값 기준)</h2>
{table(["집값", "디딤돌", "신생아 특례", "보금자리론"], policy_fit_rows(prices), num_from=9)}
<p>정책대출은 집값 외에도 소득·순자산·전용면적(디딤돌·신생아 특례는 85㎡ 이하) 요건이 있습니다.
<a href="{ROOT}/guide/didimdol.html">디딤돌대출</a>, <a href="{ROOT}/guide/newborn-special.html">신생아 특례</a>,
<a href="{ROOT}/guide/bogeumjari.html">보금자리론</a> 글에서 자세히 확인하세요.</p>
<p style="margin-top:20px"><a class="btn" href="{ROOT}/tool.html?r={r['key']}">{name} 조건으로 계산하기</a></p>
<div class="disclaimer">규제지역 지정 현황은 {C.RULES_ASOF} 기준입니다. 지정·해제는 국토교통부 주거정책심의위원회 결정에 따라 수시로 바뀌므로 계약 전 다시 확인하세요.</div>
"""
        desc = f"{name} 주택담보대출 LTV·금액 상한·스트레스 DSR과 집값·소득별 한도 표. {reg_label(r)}."
        write(f"region/{slug}.html", page(f"{name} 주택담보대출 한도", desc, body, f"{ROOT}/region/{slug}.html"))
        listing.append((slug, name, reg_label(r) if slug != "gyeonggi" else "비규제지역 (수도권)", r))

    def li(items):
        return "".join(f'<li><a href="{ROOT}/region/{s}.html">{n}</a> — {lab}</li>' for s, n, lab, _ in items)
    cap_items = [x for x in listing if x[3]["area"] != "local"]
    loc_items = [x for x in listing if x[3]["area"] == "local"]
    body = f"""
<h1>지역별 주택담보대출 규제</h1>
<p class="lead">{C.RULES_ASOF} 기준 규제지역은 서울 25개 구 전체와 경기 15곳입니다. 지역을 고르면 LTV·금액 상한·스트레스 금리와 집값별 한도 표를 볼 수 있습니다.</p>
<h2>수도권</h2><ul>{li(cap_items)}</ul>
<h2>지방 (비수도권)</h2><ul>{li(loc_items)}</ul>
<p><a href="{ROOT}/guide/regulated-areas.html">규제지역 지정 현황과 의미</a>도 함께 읽어 보세요.</p>
"""
    write("region.html", page("지역별 주택담보대출 규제", "서울·경기·인천·지방 지역별 주택담보대출 LTV, 금액 상한, 스트레스 DSR 규제 현황.",
                              body, ROOT + "/region.html"))
    return [s for s, *_ in listing]


# ─────────────────────────────────────────────────────────────
# 집값별 페이지
# ─────────────────────────────────────────────────────────────
PRICE_POINTS = [30000, 40000, 50000, 60000, 70000, 80000, 90000, 100000, 120000, 150000, 200000, 250000, 300000]
REP = [("서울·경기 규제지역", "mapo"), ("수도권 비규제 (예: 고양)", "goyang"), ("지방 (예: 대전)", "daejeon")]


def build_prices():
    for pr in PRICE_POINTS:
        rows = []
        for label, key in REP:
            r = RU.BY_KEY[key]
            rows.append([label] + [won(RU.bank(r, pr, inc)["final"]) for inc in (5000, 7000, 10000)]
                        + [won(RU.bank(r, pr, 7000, buyer="first")["final"])])
        ltv_rows = []
        for label, key in REP:
            r = RU.BY_KEY[key]
            b = RU.bank(r, pr, 100000)  # 소득 충분 → LTV·상한만
            ltv_rows.append([label, f'{b["ltv"]}%', won(b["ltv_amt"]), "없음" if math.isinf(b["cap"]) else won(b["cap"]),
                             won(min(b["ltv_amt"], b["cap"])), won(pr - min(b["ltv_amt"], b["cap"]))])
        fit = policy_fit_rows([pr])[0]
        e = pr // 10000
        nav = " ".join(f'<a href="{ROOT}/price/{v//10000}eok.html">{eok(v)}</a>' for v in PRICE_POINTS if v != pr)
        tier_note = ""
        if pr > 150000:
            tier_note = (f'<div class="warnbox">시가 {eok(pr)}은 수도권·규제지역 금액 상한 '
                         f'<strong>{"4억" if pr <= 250000 else "2억"}</strong> 구간입니다. 소득이 아무리 높아도 그 이상 대출이 나오지 않습니다.</div>')
        elif pr == 150000:
            tier_note = '<div class="tip">시가 15억 원은 6억 상한이 적용되는 마지막 구간입니다. 15억 원을 1원이라도 넘으면 상한이 4억으로 떨어집니다.</div>'
        body = f"""
<p class="crumb"><a href="{ROOT}/price.html">집값별 한도</a> › {eok(pr)}</p>
<h1>집값 {eok(pr)} 주택담보대출 한도 ({C.RULES_ASOF})</h1>
<p class="lead">{eok(pr)}짜리 집을 살 때 지역과 소득에 따라 은행 주담대가 얼마까지 나오는지, 정책대출은 쓸 수 있는지 정리했습니다.</p>
{tier_note}
<h2>소득이 충분할 때: LTV와 금액 상한</h2>
{table(["지역", "LTV (무주택)", "LTV 금액", "금액 상한", "최대 한도", "필요 자기자금"], ltv_rows)}
<h2>소득별 실제 한도 (DSR 반영)</h2>
<p>금리 4%, 변동금리, 40년(수도권 30년), 기존 대출 없음 기준입니다.</p>
{table(["지역", "연소득 5천", "7천", "1억", "7천 생애최초"], rows)}
{NOTICE}
<h2>정책대출</h2>
{table(["집값", "디딤돌", "신생아 특례", "보금자리론"], [fit], num_from=9)}
<p>디딤돌은 일반 5억 원, 신혼·자녀 2명 이상 6억 원 이하, 신생아 특례는 9억 원 이하, 보금자리론은 6억 원 이하 주택만 대상입니다.</p>
<p style="margin-top:20px"><a class="btn" href="{ROOT}/tool.html?p={pr}">집값 {eok(pr)}으로 내 조건 계산하기</a></p>
<h2>다른 집값</h2><p class="chiplinks">{nav}</p>
"""
        write(f"price/{e}eok.html", page(f"집값 {eok(pr)} 주택담보대출 한도",
                                         f"{eok(pr)} 주택 구입 시 서울·수도권·지방별 LTV, 금액 상한, 소득별 주담대 한도와 정책대출 가능 여부.",
                                         body, f"{ROOT}/price/{e}eok.html"))
    rows = []
    for pr in PRICE_POINTS:
        cells = [f'<a href="{ROOT}/price/{pr//10000}eok.html">{eok(pr)}</a>']
        for _, key in REP:
            b = RU.bank(RU.BY_KEY[key], pr, 7000)
            cells.append(won(b["final"]))
        rows.append(cells)
    body = f"""
<h1>집값별 주택담보대출 한도</h1>
<p class="lead">무주택, 연소득 7천만원, 금리 4% 기준 은행 주담대 한도입니다. 집값을 누르면 소득별 표와 정책대출 정보를 볼 수 있습니다.</p>
{table(["집값"] + [x[0] for x in REP], rows)}
"""
    write("price.html", page("집값별 주택담보대출 한도", "3억부터 30억까지 집값별 서울·수도권·지방 주택담보대출 한도 비교표.", body, ROOT + "/price.html"))


# ─────────────────────────────────────────────────────────────
# 가이드
# ─────────────────────────────────────────────────────────────
def build_guides():
    by_slug = {p["slug"]: p for p in P.POSTS}
    sections = []
    for gname, gdesc, gslugs in P.GROUPS:
        items = "".join(f'<li><a href="{ROOT}/guide/{s}.html">{by_slug[s]["title"]}</a><p>{by_slug[s]["desc"]}</p></li>'
                        for s in gslugs if s in by_slug)
        sections.append(f'<h2>{gname}</h2>\n<p class="lead" style="margin-bottom:10px;font-size:15px">{gdesc}</p>\n<ul class="postlist">{items}</ul>')
    body = f"""
<h1>주택담보대출 가이드</h1>
<p class="lead">LTV·DSR 기초부터 6·27, 10·15 대책, 정책대출까지 {len(P.POSTS)}편. 금융위원회·국토교통부 발표를 근거로 정리했습니다.</p>
{"".join(sections)}
"""
    write("guide.html", page("주택담보대출 가이드", "LTV·DSR·스트레스 DSR·규제지역·디딤돌·보금자리론 등 주택담보대출 규제를 정리한 가이드 모음.",
                             body, ROOT + "/guide.html"))
    for i, p in enumerate(P.POSTS):
        prev_p = P.POSTS[i - 1] if i > 0 else None
        next_p = P.POSTS[i + 1] if i < len(P.POSTS) - 1 else None
        nav = []
        if prev_p:
            nav.append(f'<a href="{ROOT}/guide/{prev_p["slug"]}.html">← {prev_p["title"]}</a>')
        if next_p:
            nav.append(f'<a href="{ROOT}/guide/{next_p["slug"]}.html">{next_p["title"]} →</a>')
        tags = "".join(f'<span class="badge">{t}</span>' for t in p["tags"])
        related = ""
        for gname, _d, gslugs in P.GROUPS:
            if p["slug"] in gslugs:
                sibs = [s for s in gslugs if s != p["slug"] and s in by_slug][:3]
                if sibs:
                    related = ('<h2>같은 주제의 다른 글</h2><ul>'
                               + "".join(f'<li><a href="{ROOT}/guide/{s}.html">{by_slug[s]["title"]}</a></li>' for s in sibs)
                               + '</ul>')
                break
        body = f"""
<p class="crumb"><a href="{ROOT}/guide.html">가이드</a> › {p["tags"][0]}</p>
<h1>{p["title"]}</h1>
<p class="lead">{tags} <span style="font-size:13px">{p["date"]} 작성 · {C.RULES_ASOF} 규정 기준</span></p>
{p["body"].replace("{ROOT}", ROOT)}
<div class="disclaimer">이 글은 공개된 정부 발표와 금융기관 안내를 바탕으로 작성한 참고 자료이며 금융·법률 자문을 대신하지 않습니다.
실제 대출 조건은 금융회사와 주택도시기금·한국주택금융공사에서 확인하세요.</div>
{related}
<div style="display:flex;justify-content:space-between;gap:12px;margin-top:22px;font-size:14px;flex-wrap:wrap">{''.join(nav)}</div>
<p style="margin-top:22px"><a class="btn" href="{ROOT}/tool.html">계산기로 내 한도 확인하기</a></p>
"""
        write(f"guide/{p['slug']}.html", page(p["title"], p["desc"], body, f"{ROOT}/guide/{p['slug']}.html"))


# ─────────────────────────────────────────────────────────────
# 소개·정책 페이지
# ─────────────────────────────────────────────────────────────
def build_static():
    write("about.html", page("사이트 소개", f"{C.SITE_NAME}이 어떤 규정을 근거로 대출 한도를 계산하는지 설명합니다.", f"""
<h1>사이트 소개</h1>
<p>{C.SITE_NAME}은 집을 살 때 주택담보대출이 얼마까지 나오는지 누구나 바로 확인할 수 있게 만든 무료 계산기입니다.
2025년 6·27 대책과 10·15 대책 이후 지역·집값·대출 시점에 따라 한도가 크게 달라져, 한 번에 비교할 수 있는 도구를 만들었습니다.</p>

<h2>무엇을 계산하나</h2>
<ul>
<li><strong>LTV</strong> — 규제지역·비규제지역, 무주택·생애최초·처분조건부 1주택·유주택자별 담보인정비율</li>
<li><strong>금액 상한</strong> — 수도권·규제지역 시가별 6억·4억·2억 한도</li>
<li><strong>스트레스 DSR</strong> — 지역·금리 유형별 스트레스 금리를 반영한 소득 기준 한도</li>
<li><strong>정책대출</strong> — 디딤돌대출, 신생아 특례 디딤돌, 보금자리론의 자격과 한도</li>
<li><strong>월별 비교</strong> — {RU.MONTH_MIN[:4]}년 {int(RU.MONTH_MIN[5:])}월부터 {RU.MONTH_MAX[:4]}년 {int(RU.MONTH_MAX[5:])}월까지 대출 실행 월에 따른 한도 변화</li>
</ul>

<h2>계산 근거</h2>
<ul>
<li>금융위원회 「가계부채 관리 강화 방안」(2025.6.27)</li>
<li>관계부처 합동 「주택시장 안정화 대책」(2025.10.15)과 대출수요 관리방안</li>
<li>국토교통부 투기과열지구·조정대상지역 지정 공고 (2025.10.16, 2026.7.1)</li>
<li><a href="https://better.fsc.go.kr/fsc_new/status/adminMap/PrvntcDetail.do?muNo=144&amp;postNo=5349&amp;stNo=11">금융위원회 스트레스 DSR 행정지도</a> (2026년 하반기)</li>
<li>주택도시기금 디딤돌대출·신생아 특례, 한국주택금융공사 보금자리론 상품 안내</li>
</ul>

<h2>정확도에 대해</h2>
<p>계산 결과는 <strong>참고용 추정치</strong>입니다. 다음은 실제와 차이가 날 수 있습니다.</p>
<ul>
<li><strong>은행 심사</strong> — 신용점수, 소득 인정 방식, 방공제(소액임차보증금 차감) 적용 여부</li>
<li><strong>정책대출 금리</strong> — 소득·만기별 추정치이며 우대금리는 빠져 있습니다</li>
<li><strong>2027년</strong> — 지방 스트레스 DSR 유예는 6월 30일까지 확정, 7월 이후는 미정입니다. 1월부터 바뀌는 DSR 소득 산정(소득 급증 시 2~3년 평균)은 계산에 자동 반영하지 않습니다</li>
</ul>
<p>규정이 바뀌거나 오류를 발견하시면 <a href="{ROOT}/contact.html">문의</a>로 알려 주세요. 확인 후 바로 고치겠습니다.</p>

<h2>운영자</h2>
<p>{C.OPERATOR}<br>문의: {C.EMAIL}</p>
""", ROOT + "/about.html"))

    write("privacy.html", page("개인정보처리방침", "개인정보처리방침", f"""
<h1>개인정보처리방침</h1>
<p>{C.SITE_NAME}(이하 "사이트")은 이용자의 개인정보를 소중히 다룹니다.</p>
<h2>1. 수집하는 개인정보</h2>
<p>사이트는 회원가입 절차가 없으며 이름·연락처 등 <strong>개인을 식별할 수 있는 정보를 직접 수집하지 않습니다.</strong>
계산기에 입력한 소득·집값 등은 이용자의 브라우저 안에서만 계산되며 서버로 전송되거나 저장되지 않습니다.</p>
<h2>2. 자동으로 수집되는 정보</h2>
<ul><li>접속 IP 주소, 브라우저 종류 및 버전, 운영체제</li><li>방문 일시, 방문 페이지, 이동 경로</li></ul>
<h2>3. 쿠키 및 광고</h2>
<p>사이트는 Google AdSense를 통해 광고를 게재할 수 있습니다. Google을 포함한 제3자 광고 공급업체는 쿠키를 사용하여 이용자의 이전 방문 기록을 바탕으로 광고를 제공합니다.</p>
<p>이용자는 <a href="https://www.google.com/settings/ads" target="_blank" rel="noopener">Google 광고 설정</a>에서 맞춤 광고를 해제할 수 있으며,
<a href="https://www.aboutads.info" target="_blank" rel="noopener">www.aboutads.info</a>에서 제3자 공급업체의 쿠키 사용을 거부할 수 있습니다.</p>
<h2>4. 개인정보의 제3자 제공</h2>
<p>사이트는 이용자의 개인정보를 제3자에게 제공하지 않습니다. 다만 법령에 근거한 적법한 요청은 예외로 합니다.</p>
<h2>5. 이용자의 권리</h2>
<p>이용자는 언제든지 개인정보 관련 사항의 열람·정정·삭제를 요청할 수 있습니다.</p>
<h2>6. 개인정보 보호책임자</h2>
<p>책임자: {C.OPERATOR}<br>이메일: {C.EMAIL}</p>
<h2>7. 시행일</h2>
<p>본 방침은 {C.POLICY_DATE}부터 시행됩니다. 내용이 변경될 경우 이 페이지를 통해 공지합니다.</p>
""", ROOT + "/privacy.html"))

    write("terms.html", page("이용약관", "이용약관", f"""
<h1>이용약관</h1>
<h2>제1조 (목적)</h2>
<p>본 약관은 {C.SITE_NAME}(이하 "사이트")이 제공하는 서비스의 이용 조건과 절차, 이용자와 운영자의 권리·의무를 정함을 목적으로 합니다.</p>
<h2>제2조 (서비스의 내용)</h2>
<p>사이트는 주택담보대출 한도의 <strong>추정 계산 정보</strong>와 관련 해설을 무료로 제공합니다.</p>
<h2>제3조 (정보의 성격과 면책)</h2>
<ol>
<li>사이트가 제공하는 계산 결과와 설명은 <strong>참고용 정보</strong>이며 금융·법률 자문에 해당하지 않습니다.</li>
<li>실제 대출 한도와 금리는 금융회사 심사, 담보 평가, 개별 상품 조건에 따라 달라질 수 있습니다.</li>
<li>운영자는 정보의 정확성을 위해 노력하나 완전성을 보장하지 않으며, 이용자가 사이트 정보를 근거로 내린 판단과 결과에 책임을 지지 않습니다.</li>
<li>대출 조건의 최종 확인은 금융회사, 주택도시기금, 한국주택금융공사를 통해 하시기 바랍니다.</li>
</ol>
<h2>제4조 (저작권)</h2>
<p>사이트에 게시된 콘텐츠의 저작권은 운영자에게 있습니다. 출처를 밝힌 인용은 허용됩니다.</p>
<h2>제5조 (서비스의 변경·중단)</h2>
<p>운영자는 서비스의 내용을 변경하거나 중단할 수 있으며, 이로 인한 손해에 대해 별도의 보상을 하지 않습니다.</p>
<h2>제6조 (약관의 변경)</h2>
<p>본 약관은 필요 시 변경될 수 있으며, 변경된 약관은 이 페이지에 게시한 시점부터 효력이 발생합니다.</p>
<p style="margin-top:24px">시행일: {C.POLICY_DATE}</p>
""", ROOT + "/terms.html"))

    write("contact.html", page("문의", "문의 및 오류 제보", f"""
<h1>문의</h1>
<p>계산 오류, 바뀐 규정, 빠진 지역 제보를 환영합니다. 알려 주시면 확인 후 빠르게 반영하겠습니다.</p>
<div class="card"><p style="margin:0"><strong>이메일</strong><br>{C.EMAIL}</p></div>
<h2>제보해 주시면 좋은 것</h2>
<ul>
<li>은행에서 받은 실제 한도와 계산 결과가 크게 다른 경우 (지역·집값·소득을 함께 알려 주시면 큰 도움이 됩니다)</li>
<li>규제지역 지정·해제, LTV·DSR 규정 변경</li>
<li>정책대출 조건 변경</li>
</ul>
<h2>답변</h2>
<p>1인이 운영하는 사이트라 답변까지 며칠 걸릴 수 있습니다. 개별 대출 상담은 드리기 어려우니 금융회사에 문의하세요.</p>
<h2>운영자</h2><p>{C.OPERATOR}</p>
""", ROOT + "/contact.html"))

    write("404.html", page("페이지를 찾을 수 없습니다", "요청하신 페이지가 없습니다.", f"""
<h1>페이지를 찾을 수 없습니다</h1>
<p class="lead">주소가 바뀌었거나 삭제된 페이지입니다.</p>
<p><a class="btn" href="{ROOT}/tool.html">계산기로 가기</a> <a class="btn ghost" href="{ROOT}/">홈으로</a></p>
""", ROOT + "/404.html", robots="noindex,follow"))


def build_meta(region_slugs):
    urls = [("/", "1.0", "weekly"), ("/tool.html", "1.0", "weekly"), ("/region.html", "0.8", "weekly"),
            ("/price.html", "0.8", "weekly"), ("/guide.html", "0.8", "weekly"), ("/about.html", "0.5", "monthly"),
            ("/privacy.html", "0.3", "yearly"), ("/terms.html", "0.3", "yearly"), ("/contact.html", "0.4", "monthly")]
    urls += [(f"/guide/{p['slug']}.html", "0.8", "monthly") for p in P.POSTS]
    urls += [(f"/region/{s}.html", "0.7", "monthly") for s in region_slugs]
    urls += [(f"/price/{v//10000}eok.html", "0.7", "monthly") for v in PRICE_POINTS]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, pr, cf in urls:
        sm.append(f"  <url><loc>{ROOT}{u}</loc><lastmod>{TODAY}</lastmod><changefreq>{cf}</changefreq><priority>{pr}</priority></url>")
    sm.append("</urlset>")
    write("sitemap.xml", "\n".join(sm))
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {ROOT}/sitemap.xml\n")
    write("ads.txt", f"google.com, {C.ADSENSE_CLIENT.replace('ca-pub-', 'pub-')}, DIRECT, f08c47fec0942fa0\n"
          if C.ADSENSE_CLIENT else "# 애드센스 승인 후 _config.py 의 ADSENSE_CLIENT 를 채우고 다시 빌드하세요.\n")
    write(".nojekyll", "")
    return len(urls)


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT, exist_ok=True)
    build_index()
    build_tool()
    build_embed()
    slugs = build_regions()
    build_prices()
    build_guides()
    build_static()
    n_urls = build_meta(slugs)
    n = sum(len(files) for _, _, files in os.walk(OUT))
    print(f"빌드 완료 → {OUT}/")
    print(f"  지역 페이지 {len(slugs)}개, 집값 페이지 {len(PRICE_POINTS)}개, 가이드 {len(P.POSTS)}편")
    print(f"  사이트맵 URL {n_urls}개, 전체 파일 {n}개")


if __name__ == "__main__":
    main()
