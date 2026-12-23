/* 대출 신호등 계산기 — _build.py 가 DATA(지역·규제 수치)를 앞에 붙여 tool.html·embed.html 에 넣습니다. */
(function(){
const D=window.LOAN_DATA, P=D.policy;
const $=id=>document.getElementById(id);
const num=s=>{const v=parseFloat(String(s).replace(/[^0-9.]/g,""));return isFinite(v)?v:0};
const R={};D.regions.forEach(r=>R[r.key]=r);
function won(m){m=Math.max(0,Math.round(m));const e=Math.floor(m/10000),r=m%10000;if(!e)return r.toLocaleString()+"만원";return e+"억"+(r?" "+r.toLocaleString()+"만":"")+"원";}
function eok(m){return (m/10000).toFixed(m>=100000?0:1).replace(/\.0$/,"")+"억";}
function annuity(by,rate,yrs){const m=by/12;if(m<=0)return 0;const i=rate/100/12,n=yrs*12;return i>0?m*(1-Math.pow(1+i,-n))/i:m*n;}
function payOf(a,rate,yrs){const i=rate/100/12,n=yrs*12;return a>0?(i>0?a*i/(1-Math.pow(1+i,-n)):a/n):0;}
function tier(list,v){for(const [u,x] of list){if(u===null||v<=u)return x;}return list[list.length-1][1];}

/* 지역 목록 */
const sel=$("region");
const groups={};D.regions.forEach(r=>{(groups[r.group]=groups[r.group]||[]).push(r)});
Object.entries(groups).forEach(([g,rs])=>{const og=document.createElement("optgroup");og.label=g;
  rs.forEach(r=>{const o=document.createElement("option");o.value=r.key;o.textContent=r.name;og.appendChild(o)});sel.appendChild(og)});

let buyer="none",rtype="var";
document.querySelectorAll(".seg").forEach(s=>s.addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;
  s.querySelectorAll("button").forEach(x=>x.setAttribute("aria-pressed",x===b));if(s.id==="buyer")buyer=b.dataset.v;else if(s.id==="rtype")rtype=b.dataset.v;run();}));

/* 주소 ?r=지역&p=집값(만원)&i=소득&b=구분 */
try{const q=new URLSearchParams(location.search);
  if(q.get("r")&&R[q.get("r")])sel.value=q.get("r");
  if(q.get("p"))$("price").value=(+q.get("p")).toLocaleString();
  if(q.get("i"))$("income").value=(+q.get("i")).toLocaleString();
  if(q.get("b")){const b=document.querySelector(`#buyer [data-v="${q.get("b")}"]`);if(b){buyer=q.get("b");document.querySelectorAll("#buyer button").forEach(x=>x.setAttribute("aria-pressed",x===b));}}
}catch(e){}

function isReg(r,ym){return r.reg_from==="always"||(r.reg_from&&ym>=r.reg_from);}
function rules(r,ym){
  const reg=isReg(r,ym),capArea=r.area!=="local"||reg,post=ym>="2025-10";let stress,est=false;
  if(capArea)stress=post?D.stress.capital_post:D.stress.capital_pre;
  else stress=D.stress.local;
  const ratio=(post&&capArea?D.ratio_post:D.ratio_pre);
  return {reg,capArea,post,stress,est,ratio,maxYears:capArea?D.max_years_capital:50};
}
function stressRatio(type, period, years, ratios){
  if(type==="fix"||((type==="mix"||type==="cyc")&&period>=5&&period*10>=years*7))return 0;
  if(type==="var"||period<5)return 1;
  const band=period*10<years*3?0:period*10<years*5?1:2;
  return ratios[type][band];
}
function calc(p,ym){
  const r=R[p.region],ru=rules(r,ym);let ltv;
  if(buyer==="first")ltv=ru.capArea?70:80;else if(buyer==="multi")ltv=ru.capArea?0:60;else ltv=ru.reg?(ru.post?40:50):70;
  const ltvAmt=p.price*ltv/100;let cap=Infinity,capTxt="비수도권 비규제지역은 금액 상한 없음";
  if(ru.capArea){if(!ru.post){cap=D.cap_old;capTxt="수도권·규제지역 일괄 6억원";}
    else if(p.price<=150000){cap=60000;capTxt="시가 15억 이하 → 6억원";}
    else if(p.price<=250000){cap=40000;capTxt="시가 15억 초과~25억 → 4억원";}
    else{cap=20000;capTxt="시가 25억 초과 → 2억원";}}
  const years=Math.min(p.years,ru.maxYears),sAdd=ru.stress*stressRatio(rtype,p.period,years,ru.ratio),sRate=p.rate+sAdd;
  const dsrAmt=annuity(p.income*D.dsr-p.debt,sRate,years);
  const fin=Math.max(0,Math.min(ltvAmt,cap,dsrAmt,p.price));
  const bind=fin===ltvAmt?"ltv":fin===cap?"cap":"dsr";
  return {ru,r,ltv,ltvAmt,cap,capTxt,dsrAmt,fin,bind,years,sAdd,sRate,pay:payOf(fin,p.rate,years)};
}

/* 정책대출 */
function mk(name,reasons,cap,ltv,bang,rate,yrs,p,capTxt,dti){
  const ltvAmt=Math.max(0,p.price*ltv/100-bang),dtiAmt=annuity(p.income*dti/100-p.debt,rate,yrs);
  const lim=Math.max(0,Math.min(cap,ltvAmt,dtiAmt));
  const bind=lim===cap?capTxt:lim===ltvAmt?`LTV ${ltv}%${bang?" − 방공제":""}`:`DTI ${dti}%`;
  return {name,ok:!reasons.length,reasons,lim,rate,yrs,pay:payOf(lim,rate,yrs),bind};
}
function areaRule(hh,eup){return hh==="single"?(eup?70:60):(eup?100:85);}
function policy(p,c){
  const r=c.r,ru=c.ru,metro=r.area!=="local";
  const assetLimit=$("month").value>="2027-01"?53900:51100;
  const hh=$("hh").value,area=num($("area").value),asset=num($("asset").value),dual=$("dual").checked;
  const eup=!metro&&$("eup").checked,first=buyer==="first",homeless=first||buyer==="none";
  const bang=metro?r.bang:0,ta=P.term_add,out=[];
  { const d=P.didimdol,r2=[],yrs=Math.min(p.years,d.max_years);
    const incLim=hh==="newlywed"?d.income.newlywed:(hh==="kids2"||first)?d.income.first:d.income.normal;
    const priceLim=(hh==="newlywed"||hh==="kids2")?d.price.newlywed:hh==="single"?d.price.single:d.price.normal;
    const aLim=areaRule(hh,eup);
    const cap=hh==="single"?(first?d.cap.single_first:d.cap.single):(hh==="newlywed"||hh==="kids2")?d.cap.newlywed:first?d.cap.first:d.cap.normal;
    if(!homeless)r2.push("무주택 세대주만 신청 가능");
    if(p.income>incLim)r2.push(`소득 ${incLim.toLocaleString()}만원 초과`);
    if(asset>assetLimit)r2.push("순자산 "+assetLimit/10000+"억 초과");
    if(p.price>priceLim)r2.push(`주택가격 ${eok(priceLim)} 초과`);
    if(area>aLim)r2.push(`전용 ${aLim}㎡ 초과`);
    const rate=tier(d.rate_base,p.income)+(ta[yrs]??.3);
    out.push({...mk("디딤돌대출",r2,cap,first&&!ru.capArea?80:70,bang,rate,yrs,p,`가구 한도 ${eok(cap)}`,d.dti),aLim,area});}
  { const d=P.newborn,r2=[],yrs=Math.min(p.years,d.max_years),incLim=dual?d.income_dual:d.income,aLim=eup?100:85;
    if(hh!=="newborn")r2.push("2년 내 출산·입양 가구만 해당");
    if(!homeless)r2.push("무주택 세대주만 신청 가능");
    if(p.income>incLim)r2.push(`소득 ${eok(incLim)} 초과`);
    if(asset>assetLimit)r2.push("순자산 "+assetLimit/10000+"억 초과");
    if(p.price>d.price)r2.push("주택가격 9억 초과");
    if(area>aLim)r2.push(`전용 ${aLim}㎡ 초과`);
    let base=tier(d.rate_base,p.income);if(!metro)base-=.2;
    const rate=Math.max(1.6,base+(ta[yrs]??.3));
    out.push({...mk("신생아 특례 디딤돌",r2,d.cap,first&&!ru.capArea?80:70,bang,rate,yrs,p,"상품 한도 4억",d.dti),aLim,area});}
  { const d=P.bogeum,r2=[],yrs=Math.min(p.years,d.max_years);
    const incLim=d.income[hh]||d.income.normal,cap=first?d.cap_first:hh==="kids2"?d.cap_kids2:d.cap;
    if(buyer==="multi")r2.push("무주택 또는 처분조건부 1주택만 가능");
    if(p.income>incLim)r2.push(`소득 ${incLim.toLocaleString()}만원 초과`);
    if(p.price>d.price)r2.push("주택가격 6억 초과");
    const reduced=ru.reg&&!first&&!(homeless&&p.price<=d.price&&p.income<=d.income.normal);
    const ltv=first?(ru.capArea?70:80):reduced?60:70;
    const rate=d.rate[yrs]+(ru.reg?d.reg_rate_add:0);
    out.push(mk("보금자리론",r2,cap,ltv,0,rate,yrs,p,`상품 한도 ${eok(cap)}`,reduced?d.dti_reg:d.dti));}
  return out;
}
function renderPolicy(p,c){
  const list=[{name:"은행 주담대",ok:c.fin>0,reasons:c.fin>0?[]:["이 조건에서는 대출 불가"],lim:c.fin,rate:p.rate,yrs:c.years,pay:c.pay,
    bind:{ltv:"LTV",cap:"금액 상한",dsr:"스트레스 DSR"}[c.bind],bank:1},...policy(p,c)];
  const okL=list.filter(x=>x.ok&&x.lim>0).slice().sort((a,b)=>Math.round(b.lim)-Math.round(a.lim)||a.rate-b.rate);
  const best=okL[0];
  $("pol").innerHTML=list.map(x=>{const isBest=x===best;
    return `<article class="pc${isBest?" best":""}${x.ok?"":" off"}">
      <div class="top"><h3>${x.name}</h3><span class="pill${x.ok?"":" no"}">${x.ok?(isBest?"한도 최대":"기본 요건 충족"):"자격 미달"}</span></div>
      <div class="amt">${x.ok?won(x.lim):"-"}</div>
      ${x.ok?`<dl><dt>금리${x.bank?"":" (추정)"}</dt><dd>${x.rate.toFixed(2)}%</dd><dt>만기</dt><dd>${x.yrs}년</dd><dt>월 상환</dt><dd>${won(x.pay)}</dd></dl><p class="why">결정 요인: ${x.bind}</p>`
        :`<ul>${x.reasons.map(t=>`<li>${t}</li>`).join("")}</ul>`}
      ${x.aLim?`<p class="area"><span>면적 기준 전용 ${x.aLim}㎡ 이하</span><b class="${x.area>x.aLim?"no":""}">${x.area?(x.area>x.aLim?"초과":"충족"):"-"}</b></p>`
        :`<p class="area"><span>면적 기준</span><span>제한 없음</span></p>`}
    </article>`}).join("");
}

const MS=[];(function(){let [y,m]=D.month_min.split("-").map(Number);const [ey,em]=D.month_max.split("-").map(Number);
  while(y<ey||(y===ey&&m<=em)){MS.push(y+"-"+String(m).padStart(2,"0"));m++;if(m>12){m=1;y++;}}})();

function fmt(el){const v=num(el.value);el.value=v?v.toLocaleString():"0";}
["price","income","debt","asset"].forEach(id=>$(id).addEventListener("blur",e=>fmt(e.target)));
["region","price","income","debt","rate","years","month","area","hh","asset","dual","eup","fixedPeriod"].forEach(id=>$(id).addEventListener("input",run));
$("bars").addEventListener("click",e=>{const b=e.target.closest(".b");if(b){$("month").value=b.dataset.m;run();}});

function run(){
  let ym=$("month").value||D.now;if(ym<D.month_min)ym=D.month_min;if(ym>D.month_max)ym=D.month_max;
  $("fixedPeriodField").hidden=rtype!=="mix"&&rtype!=="cyc";
  const p={period:num($("fixedPeriod").value)||5,region:sel.value,price:num($("price").value),income:num($("income").value),debt:num($("debt").value),rate:num($("rate").value),years:+$("years").value};
  $("priceHint").textContent=p.price?won(p.price):"";
  const c=calc(p,ym),ru=c.ru,r=c.r;
  $("regionHint").textContent=ru.reg?"규제지역(조정대상·투기과열)으로 계산":(r.area!=="local"?"수도권 비규제지역으로 계산":"지방 비규제지역으로 계산")+(r.reg_from&&r.reg_from!=="always"&&!ru.reg?` · ${r.reg_from.replace("-",".")}부터 규제지역`:"");
  const local=r.area==="local";$("eup").disabled=!local;if(!local)$("eup").checked=false;
  const tags=[[ru.reg?"규제지역":r.area!=="local"?"수도권":"지방",0],[`LTV ${c.ltv}%`,0]];
  if(c.years<p.years)tags.push([`만기 ${c.years}년으로 제한`,1]);
  if(ru.est)tags.push(["2027년 규정은 가정치",1]);
  if((buyer==="first"||buyer==="none")&&ru.capArea)tags.push(["6개월 내 전입 의무",1]);
  $("tags").innerHTML=tags.map(([t,w])=>`<span class="tag${w?" w":""}">${t}</span>`).join("");
  $("final").textContent=won(c.fin);
  const names={ltv:"LTV 한도가",cap:"금액 상한이",dsr:"소득 기준 DSR 한도가"};
  $("why").textContent=c.ltv===0?"수도권·규제지역에서 집을 보유한 채 추가로 사는 경우 주택구입 목적 주담대가 나오지 않습니다.":`세 가지 한도 중 ${names[c.bind]} 가장 낮아 이 금액이 최종 한도가 됩니다.`;
  $("cash").textContent=won(p.price-c.fin);$("pay").textContent=won(c.pay);$("stress").textContent=c.sRate.toFixed(2)+"%";
  $("v1").textContent=won(c.ltvAmt);$("p1").textContent=`집값 ${eok(p.price)} × ${c.ltv}%`;
  $("v2").textContent=c.cap===Infinity?"없음":won(c.cap);$("p2").textContent=c.capTxt;
  $("v3").textContent=won(c.dsrAmt);$("p3").textContent=`금리 ${p.rate}% + 스트레스 ${c.sAdd.toFixed(2)}%p, ${c.years}년`;
  ["ltv","cap","dsr"].forEach((k,i)=>{const g=$("g"+(i+1));g.classList.toggle("bind",c.bind===k);});
  const ar=num($("area").value);$("areaHint").textContent=ar?`약 ${(ar/3.3058).toFixed(1)}평`:"";
  renderPolicy(p,c);
  const vals=MS.map(m=>calc(p,m)),mx=Math.max(...vals.map(v=>v.fin),1);
  $("bars").innerHTML=vals.map((v,i)=>`<button type="button" class="b${MS[i]===ym?" on":""}${v.ru.est?" est":""}" data-m="${MS[i]}" data-v="${eok(v.fin)}" aria-label="${MS[i]} ${won(v.fin)}"><i style="height:${(v.fin/mx*100).toFixed(1)}%"></i></button>`).join("");
  $("axis").innerHTML=MS.map(m=>`<span>${m.endsWith("-01")||m===MS[0]?m.slice(2,4)+"."+m.slice(5):m.slice(5)}</span>`).join("");
}
window.loanRun=run;run();
})();
