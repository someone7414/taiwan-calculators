#!/usr/bin/env python3
"""Generates the static HTML pages for the site.

Run from anywhere:  python3 _build/build.py
Edit CONFIG below, then re-run. Folders starting with "_" are not published by GitHub Pages.
"""
import json
import os
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CONFIG = {
    # Full public URL with trailing slash, used for canonical links and the sitemap.
    "site_url": "https://someone7414.github.io/taiwan-calculators/",
    # Your Ko-fi page name (https://ko-fi.com/<name>). Leave "" to hide the support box.
    "kofi": "",
    # Buy Me a Coffee page id (buymeacoffee.com/<id>). Leave "" to hide the floating widget.
    "bmc_id": "oscarkuo",
    # AdSense publisher id like "ca-pub-1234567890123456". Leave "" until approved.
    "adsense_client": "",
    "contact_email": "",
}

SITE_ZH = "台灣生活計算機"
SITE_EN = "Taiwan Life Calculators"


def Z(zh, en, tag="span"):
    return f'<{tag} lang="zh-Hant">{zh}</{tag}><{tag} lang="en">{en}</{tag}>'


# --------------------------------------------------------------------------- pages
PAGES = []


def page(slug, title_zh, title_en, desc_zh, desc_en, body, script="", in_nav=True):
    PAGES.append(dict(slug=slug, title_zh=title_zh, title_en=title_en,
                      desc_zh=desc_zh, desc_en=desc_en, body=body, script=script, in_nav=in_nav))


# ---- ROC year -------------------------------------------------------------------
page(
    "roc-year", "民國年西元年換算", "ROC (Minguo) year converter",
    "民國年與西元年快速互換，並計算實歲、虛歲與生肖。附民國年對照表。",
    "Convert between Taiwan's Minguo (ROC) calendar years and Western years, and work out age and zodiac sign.",
    f"""
<div class="card">
  <div class="grid">
    <div><label for="ad">{Z("西元年", "Western year (AD)")}</label><input id="ad" type="number" inputmode="numeric"></div>
    <div><label for="roc">{Z("民國年", "ROC year")}<span class="hint">{Z("民國前請輸入負數，例如民前1年輸入 -1", "Use a negative number for years before 1912 (e.g. -1)")}</span></label><input id="roc" type="number" inputmode="numeric"></div>
  </div>
  <div class="result" id="yearResult"></div>
</div>
<div class="card">
  <h2>{Z("出生年月日算年齡", "Age from date of birth")}</h2>
  <div class="grid">
    <div><label for="dob">{Z("出生日期（西元）", "Date of birth")}</label><input id="dob" type="date"></div>
    <div><label for="on">{Z("計算日期", "As of date")}</label><input id="on" type="date"></div>
  </div>
  <div class="result" id="ageResult"></div>
</div>
<div class="card">
  <h2>{Z("民國年對照表", "Conversion table")}</h2>
  <div class="table-scroll"><table id="table"><thead><tr><th>{Z("民國", "ROC")}</th><th>{Z("西元", "AD")}</th><th>{Z("生肖", "Zodiac")}</th></tr></thead><tbody></tbody></table></div>
</div>
<div class="card explain">
  <h2>{Z("怎麼換算？", "How does it work?")}</h2>
  <p lang="zh-Hant">民國元年是西元 1912 年，所以<strong>西元年 − 1911 = 民國年</strong>，<strong>民國年 + 1911 = 西元年</strong>。例如民國 115 年就是西元 2026 年。1912 年以前稱為「民國前」，西元 1911 年是民前 1 年。</p>
  <p lang="en">Year 1 of the Republic of China (Minguo) is 1912, so <strong>AD − 1911 = ROC year</strong> and <strong>ROC + 1911 = AD</strong>. ROC year 115 is 2026. Taiwanese forms, receipts and ID cards use ROC years.</p>
  <p lang="zh-Hant">生肖以農曆新年為界：國曆 1、2 月出生的人，請確認生日是否在當年春節之前，若是則屬前一年的生肖。實歲為足歲年齡；虛歲為出生即算一歲、每過一次農曆年加一歲，這裡以「國曆年份差 + 1」近似。</p>
  <p lang="en">Zodiac signs change at Lunar New Year, so people born in January or February may belong to the previous year's sign. "Nominal age" (虛歲) counts one year at birth and adds one each new year; here it is approximated as year difference + 1.</p>
</div>
""",
    """
const ZH = ["鼠","牛","虎","兔","龍","蛇","馬","羊","猴","雞","狗","豬"];
const EN = ["Rat","Ox","Tiger","Rabbit","Dragon","Snake","Horse","Goat","Monkey","Rooster","Dog","Pig"];
const zodiac = y => { const i = ((y - 4) % 12 + 12) % 12; return TW.t(ZH[i], EN[i]); };
// label for a Western year: 1912 = 民國1年, 1911 = 民前1年 (there is no year 0)
const rocLabel = y => y >= 1912 ? TW.t("民國 " + (y - 1911) + " 年", "ROC " + (y - 1911)) : TW.t("民前 " + (1912 - y) + " 年", (1912 - y) + " yr before ROC");
const ad = document.getElementById("ad"), roc = document.getElementById("roc");
const thisYear = new Date().getFullYear();
const toRoc = y => y >= 1912 ? y - 1911 : y - 1912;
ad.value = thisYear; roc.value = toRoc(thisYear);
ad.addEventListener("input", () => { if (ad.value) roc.value = toRoc(+ad.value); });
roc.addEventListener("input", () => { const r = +roc.value; if (r) ad.value = r < 0 ? r + 1912 : r + 1911; });
const today = new Date().toISOString().slice(0, 10);
document.getElementById("on").value = today;

function renderYear() {
  const y = +ad.value; if (!y) { document.getElementById("yearResult").innerHTML = ""; return; }
  document.getElementById("yearResult").innerHTML =
    `<div class="big">${TW.t("西元", "AD")} ${y} = ${rocLabel(y)}</div>` +
    `<dl><dt>${TW.t("生肖", "Zodiac")}</dt><dd>${zodiac(y)}</dd>` +
    `<dt>${TW.t("距今", "Years from now")}</dt><dd>${y - thisYear}</dd></dl>`;
}
function renderAge() {
  const dob = document.getElementById("dob").value, on = document.getElementById("on").value;
  const box = document.getElementById("ageResult");
  if (!dob || !on) { box.innerHTML = `<span>${TW.t("請輸入出生日期", "Enter a date of birth")}</span>`; return; }
  const b = new Date(dob), o = new Date(on);
  let age = o.getFullYear() - b.getFullYear();
  if (o.getMonth() < b.getMonth() || (o.getMonth() === b.getMonth() && o.getDate() < b.getDate())) age--;
  const nominal = o.getFullYear() - b.getFullYear() + 1;
  const by = b.getFullYear();
  box.innerHTML = `<div class="big">${TW.t("實歲 " + age + " 歲", age + " years old")}</div>` +
    `<dl><dt>${TW.t("虛歲（約）", "Nominal age (approx.)")}</dt><dd>${nominal}</dd>` +
    `<dt>${TW.t("出生年（民國）", "Birth year (ROC)")}</dt><dd>${rocLabel(by)}</dd>` +
    `<dt>${TW.t("生肖", "Zodiac")}</dt><dd>${zodiac(by)}</dd></dl>`;
}
function renderTable() {
  const rows = [];
  for (let y = thisYear + 5; y >= 1930; y--) rows.push(`<tr><td>${rocLabel(y)}</td><td>${y}</td><td>${zodiac(y)}</td></tr>`);
  document.querySelector("#table tbody").innerHTML = rows.join("");
}
TW.bind(() => { renderYear(); renderAge(); });
document.addEventListener("langchange", renderTable);
renderTable();
""",
)

# ---- Ping ---------------------------------------------------------------------
page(
    "ping", "坪數換算（坪、平方公尺、平方英尺）", "Ping to square metres converter",
    "坪、平方公尺、平方英尺即時互換，並換算每坪單價與每平方公尺單價。",
    "Convert Taiwan's ping (坪) to square metres and square feet, and convert price per ping to price per m².",
    f"""
<div class="card">
  <div class="grid">
    <div><label for="ping">{Z("坪", "Ping (坪)")}</label><input id="ping" type="number" inputmode="decimal" step="any" value="30"></div>
    <div><label for="sqm">{Z("平方公尺 (m²)", "Square metres (m²)")}</label><input id="sqm" type="number" inputmode="decimal" step="any"></div>
    <div><label for="sqft">{Z("平方英尺 (ft²)", "Square feet (ft²)")}</label><input id="sqft" type="number" inputmode="decimal" step="any"></div>
  </div>
</div>
<div class="card">
  <h2>{Z("單價換算", "Price per area")}</h2>
  <div class="grid">
    <div><label for="ppp">{Z("每坪單價（萬元）", "Price per ping (NT$10,000)")}</label><input id="ppp" type="number" inputmode="decimal" step="any" value="60"></div>
  </div>
  <div class="result" id="priceResult"></div>
</div>
<div class="card explain">
  <h2>{Z("1 坪是多少平方公尺？", "How big is one ping?")}</h2>
  <p lang="zh-Hant"><strong>1 坪 = 400/121 ≈ 3.3058 平方公尺</strong>，約等於兩張榻榻米；反過來 <strong>1 平方公尺 = 0.3025 坪</strong>。1 平方公尺約等於 10.764 平方英尺。房屋權狀上的面積以平方公尺登記，房仲廣告則常用坪，買房比價時可用此工具換算。</p>
  <p lang="en"><strong>1 ping = 400/121 ≈ 3.3058 m²</strong>, about the size of two tatami mats, and <strong>1 m² = 0.3025 ping</strong>. Property titles in Taiwan record area in m², but listings usually quote ping, so this helps compare prices.</p>
</div>
""",
    """
const M2_PER_PING = 400 / 121, FT2_PER_M2 = 10.7639104;
const p = document.getElementById("ping"), m = document.getElementById("sqm"), f = document.getElementById("sqft");
const fmt = v => +v.toFixed(4);
const fromPing = () => { const v = +p.value; m.value = fmt(v * M2_PER_PING); f.value = fmt(v * M2_PER_PING * FT2_PER_M2); };
p.addEventListener("input", fromPing);
m.addEventListener("input", () => { const v = +m.value; p.value = fmt(v / M2_PER_PING); f.value = fmt(v * FT2_PER_M2); });
f.addEventListener("input", () => { const v = +f.value / FT2_PER_M2; m.value = fmt(v); p.value = fmt(v / M2_PER_PING); });
fromPing();
TW.bind(() => {
  const ppp = TW.val("ppp") * 10000, area = TW.val("ping");
  document.getElementById("priceResult").innerHTML =
    `<dl><dt>${TW.t("每平方公尺單價", "Price per m²")}</dt><dd>${TW.money(ppp / M2_PER_PING)}</dd>` +
    `<dt>${TW.t("總價（依上方坪數）", "Total for the area above")}</dt><dd>${TW.money(ppp * area)}</dd></dl>`;
});
""",
)

# ---- Mortgage -----------------------------------------------------------------
page(
    "mortgage", "房貸試算（本息平均、本金平均、寬限期）", "Mortgage calculator (Taiwan)",
    "輸入貸款金額、利率、年限與寬限期，試算每月房貸、總利息與逐年攤還表。支援本息平均攤還與本金平均攤還。",
    "Work out monthly mortgage payments, total interest and a yearly schedule, with interest-only grace periods as used by Taiwanese banks.",
    f"""
<div class="card">
  <div class="grid">
    <div><label for="amt">{Z("貸款金額（萬元）", "Loan amount (NT$10,000)")}</label><input id="amt" type="number" inputmode="decimal" step="any" value="1000"></div>
    <div><label for="rate">{Z("年利率 (%)", "Annual interest rate (%)")}</label><input id="rate" type="number" inputmode="decimal" step="any" value="2.185"></div>
    <div><label for="yrs">{Z("貸款年限（年）", "Term (years)")}</label><input id="yrs" type="number" inputmode="numeric" value="30" min="1" max="50"></div>
    <div><label for="grace">{Z("寬限期（年）", "Interest-only years")}<span class="hint">{Z("寬限期內只繳利息", "Interest only during this period")}</span></label><input id="grace" type="number" inputmode="numeric" value="0" min="0" max="10"></div>
  </div>
  <div class="row-radio" style="margin-top:14px">
    <label><input type="radio" name="method" value="annuity" checked> {Z("本息平均攤還", "Equal payments")}</label>
    <label><input type="radio" name="method" value="principal"> {Z("本金平均攤還", "Equal principal")}</label>
  </div>
  <div class="result" id="result"></div>
  <div class="table-scroll"><table id="sched"><thead></thead><tbody></tbody></table></div>
</div>
<div class="card explain">
  <h2>{Z("本息平均 vs 本金平均", "Equal payments vs equal principal")}</h2>
  <p lang="zh-Hant"><strong>本息平均攤還</strong>每月繳款金額固定，前期繳的多是利息，適合想要穩定月付的人。<strong>本金平均攤還</strong>每月償還相同本金，利息隨餘額遞減，所以前期月付較高，但總利息較少。</p>
  <p lang="zh-Hant"><strong>寬限期</strong>是只繳利息、不還本金的期間。寬限期過後，本金要在剩下的年限內還完，月付會明顯變高，總利息也會增加。實際利率與條件以銀行核貸為準。</p>
  <p lang="en"><strong>Equal payments</strong> keep the monthly amount fixed. <strong>Equal principal</strong> repays the same principal each month, so early payments are higher but total interest is lower. A <strong>grace period</strong> (寬限期) means paying interest only; afterwards the principal must be repaid over the remaining years. Your bank's offer is what counts.</p>
</div>
""",
    """
TW.bind(() => {
  const P = TW.val("amt") * 10000, rate = TW.val("rate") / 100 / 12;
  const n = Math.round(TW.val("yrs") * 12), g = Math.min(Math.round((TW.val("grace") || 0) * 12), n - 1);
  const method = document.querySelector('input[name="method"]:checked').value;
  const box = document.getElementById("result");
  if (!(P > 0) || !(n > 0) || !(rate >= 0)) { box.innerHTML = TW.t("請輸入有效數字", "Enter valid numbers"); return; }
  const m = n - g;
  let bal = P, totalInt = 0, rows = [], yr = { pay: 0, int: 0, prin: 0 }, first = null, afterGrace = null;
  const annuity = rate === 0 ? P / m : P * rate / (1 - Math.pow(1 + rate, -m));
  for (let i = 1; i <= n; i++) {
    const interest = bal * rate;
    let principal = 0;
    if (i > g) principal = method === "annuity" ? annuity - interest : P / m;
    if (i === n) principal = bal;
    const pay = principal + interest;
    bal -= principal; totalInt += interest;
    if (i === 1) first = pay;
    if (i === g + 1) afterGrace = pay;
    yr.pay += pay; yr.int += interest; yr.prin += principal;
    if (i % 12 === 0 || i === n) {
      rows.push(`<tr><td>${Math.ceil(i / 12)}</td><td>${TW.num(yr.pay, 0)}</td><td>${TW.num(yr.prin, 0)}</td><td>${TW.num(yr.int, 0)}</td><td>${TW.num(Math.max(bal, 0), 0)}</td></tr>`);
      yr = { pay: 0, int: 0, prin: 0 };
    }
  }
  let dl = "";
  if (g > 0) dl += `<dt>${TW.t("寬限期月付（只繳息）", "Monthly during grace (interest only)")}</dt><dd>${TW.money(first)}</dd>`;
  if (method === "principal") dl += `<dt>${TW.t("最後一期月付", "Last monthly payment")}</dt><dd>${TW.money(P / m * (1 + rate))}</dd>`;
  dl += `<dt>${TW.t("總利息", "Total interest")}</dt><dd>${TW.money(totalInt)}</dd><dt>${TW.t("本息合計", "Total repaid")}</dt><dd>${TW.money(P + totalInt)}</dd>`;
  const label = g > 0 ? TW.t("寬限期後每月應繳", "Monthly payment after grace") : (method === "principal" ? TW.t("首期每月應繳", "First monthly payment") : TW.t("每月應繳", "Monthly payment"));
  box.innerHTML = `<div>${label}</div><div class="big">${TW.money(afterGrace)}</div><dl>${dl}</dl>`;
  document.querySelector("#sched thead").innerHTML = `<tr><th>${TW.t("年", "Year")}</th><th>${TW.t("年繳金額", "Paid")}</th><th>${TW.t("本金", "Principal")}</th><th>${TW.t("利息", "Interest")}</th><th>${TW.t("剩餘本金", "Balance")}</th></tr>`;
  document.querySelector("#sched tbody").innerHTML = rows.join("");
});
""",
)

# ---- Annual leave -------------------------------------------------------------
page(
    "annual-leave", "特休天數計算（勞基法第38條）", "Annual leave calculator (Taiwan Labor Standards Act)",
    "輸入到職日，依勞基法第38條計算你的特別休假天數、年資與下一次特休增加的日期。",
    "Enter your start date to see how many days of paid annual leave Taiwan's Labor Standards Act (Article 38) gives you.",
    f"""
<div class="card">
  <div class="grid">
    <div><label for="start">{Z("到職日", "Start date")}</label><input id="start" type="date"></div>
    <div><label for="asof">{Z("計算日期", "As of date")}</label><input id="asof" type="date"></div>
  </div>
  <div class="result" id="result"></div>
</div>
<div class="card">
  <h2>{Z("特休天數對照表", "Leave by length of service")}</h2>
  <table><thead><tr><th>{Z("年資", "Service")}</th><th>{Z("特休天數", "Days")}</th></tr></thead><tbody id="table"></tbody></table>
</div>
<div class="card explain">
  <h2>{Z("法律怎麼規定？", "What does the law say?")}</h2>
  <p lang="zh-Hant">依<a href="https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=N0030001&flno=38" rel="noopener">勞動基準法第38條</a>，勞工在同一雇主繼續工作滿一定期間，每年應給予特別休假：滿6個月未滿1年 3 日；滿1年未滿2年 7 日；滿2年未滿3年 10 日；滿3年未滿5年 每年 14 日；滿5年未滿10年 每年 15 日；滿10年以上者，每一年加給1日，加至30日為止。</p>
  <p lang="zh-Hant">本工具依「週年制」（以到職日起算）計算。若公司採曆年制或會計年度制，天數會依比例調整，但整體不得少於週年制。年度終結未休完的特休，雇主應發給工資或經勞雇雙方協商遞延至次一年度。</p>
  <p lang="en">Under <a href="https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=N0030001&flno=38" rel="noopener">Article 38 of the Labor Standards Act</a>, employees get 3 days after 6 months, 7 days after 1 year, 10 after 2 years, 14 a year after 3 years, 15 a year after 5 years, and one more day per year after 10 years, up to 30 days. This tool uses the anniversary method; employers using the calendar-year method prorate, but you may not end up with fewer days. Unused leave must be paid out or, by agreement, carried over to the next year.</p>
</div>
""",
    """
// days entitled for a period that starts after `months` of service
function daysFor(months) {
  if (months < 6) return 0;
  if (months < 12) return 3;
  const y = Math.floor(months / 12);
  if (y < 2) return 7;
  if (y < 3) return 10;
  if (y < 5) return 14;
  if (y < 10) return 15;
  return Math.min(15 + (y - 9), 30);
}
function addMonths(d, m) { const r = new Date(d); r.setMonth(r.getMonth() + m); return r; }
function monthsBetween(a, b) {
  let m = (b.getFullYear() - a.getFullYear()) * 12 + (b.getMonth() - a.getMonth());
  if (b.getDate() < a.getDate()) m--;
  return m;
}
const ymd = d => d.toISOString().slice(0, 10);
document.getElementById("asof").value = ymd(new Date());
function table() {
  const rows = [[TW.t("滿6個月", "6 months"), 3], [TW.t("滿1年", "1 year"), 7], [TW.t("滿2年", "2 years"), 10], [TW.t("滿3年、4年", "3–4 years"), 14], [TW.t("滿5年～9年", "5–9 years"), 15]];
  for (let y = 10; y <= 24; y++) rows.push([TW.t("滿" + y + "年", y + " years") + (y === 24 ? TW.t("以上", "+") : ""), Math.min(15 + y - 9, 30)]);
  document.getElementById("table").innerHTML = rows.map(r => `<tr><td>${r[0]}</td><td>${r[1]}</td></tr>`).join("");
}
TW.bind(() => {
  table();
  const s = document.getElementById("start").value, a = document.getElementById("asof").value;
  const box = document.getElementById("result");
  if (!s || !a) { box.innerHTML = TW.t("請輸入到職日", "Enter your start date"); return; }
  const start = new Date(s), asof = new Date(a);
  const months = monthsBetween(start, asof);
  if (months < 0) { box.innerHTML = TW.t("計算日期早於到職日", "The as-of date is before the start date"); return; }
  const days = daysFor(months);
  // milestones are 6 months, then every 12 months
  const nextM = months < 6 ? 6 : (Math.floor(months / 12) + 1) * 12;
  const next = addMonths(start, nextM);
  const y = Math.floor(months / 12), mo = months % 12;
  box.innerHTML = `<div>${TW.t("目前這一期可休", "Current entitlement")}</div><div class="big">${days} ${TW.t("天", "days")}</div>` +
    `<dl><dt>${TW.t("年資", "Service")}</dt><dd>${TW.t(y + " 年 " + mo + " 個月", y + " yr " + mo + " mo")}</dd>` +
    `<dt>${TW.t("下次特休發放日", "Next entitlement date")}</dt><dd>${ymd(next)}</dd>` +
    `<dt>${TW.t("屆時天數", "Days from then")}</dt><dd>${daysFor(nextM)}</dd></dl>`;
});
""",
)

# ---- Overtime -----------------------------------------------------------------
page(
    "overtime", "加班費計算（平日、休息日）", "Overtime pay calculator (Taiwan)",
    "依勞基法第24條計算平日延長工時與休息日加班費，月薪、時薪皆可試算，並檢查是否低於最低工資。",
    "Calculate weekday and rest-day overtime pay under Article 24 of Taiwan's Labor Standards Act, for monthly or hourly pay.",
    f"""
<div class="card">
  <div class="row-radio" style="margin-bottom:12px">
    <label><input type="radio" name="basis" value="month" checked> {Z("月薪", "Monthly salary")}</label>
    <label><input type="radio" name="basis" value="hour"> {Z("時薪", "Hourly wage")}</label>
  </div>
  <div class="grid">
    <div><label for="pay">{Z("薪資（元）", "Pay (NT$)")}<span class="hint">{Z("月薪請填經常性薪資（底薪＋固定津貼）", "Monthly: base pay plus regular allowances")}</span></label><input id="pay" type="number" inputmode="numeric" value="40000"></div>
    <div><label for="wd">{Z("平日加班時數（本月合計）", "Weekday overtime hours (this month)")}</label><input id="wd" type="number" inputmode="decimal" step="0.5" value="0" min="0"></div>
    <div><label for="wdDays">{Z("平日加班天數", "Weekday overtime days")}<span class="hint">{Z("用來判斷每天前2小時與後2小時", "Used to split each day's first 2 hours from the next 2")}</span></label><input id="wdDays" type="number" inputmode="numeric" value="0" min="0"></div>
  </div>
  <div class="grid" style="margin-top:14px">
    <div><label for="rd">{Z("休息日加班時數（單日）", "Rest-day hours worked (one day)")}</label><input id="rd" type="number" inputmode="decimal" step="0.5" value="0" min="0" max="12"></div>
    <div><label for="rdDays">{Z("休息日加班天數", "Rest days worked")}</label><input id="rdDays" type="number" inputmode="numeric" value="0" min="0"></div>
  </div>
  <div class="result" id="result"></div>
</div>
<div class="card explain">
  <h2>{Z("加班費怎麼算？", "How is overtime calculated?")}</h2>
  <p lang="zh-Hant">月薪制的平日每小時工資額＝<strong>月薪 ÷ 30 ÷ 8</strong>（即 ÷ 240）。依<a href="https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=N0030001&flno=24" rel="noopener">勞基法第24條</a>：</p>
  <ul lang="zh-Hant">
    <li>平日延長工時：前 2 小時加給 1/3 以上（×1.34），再延長 2 小時加給 2/3 以上（×1.67）。</li>
    <li>休息日工作：前 2 小時另再加給 1⅓ 以上，第 3～8 小時另再加給 1⅔ 以上，第 9～12 小時另再加給 2⅔ 以上，依實際工作時數計算。</li>
    <li>國定假日或例假日出勤另有規定（工資加倍發給），本工具未包含。</li>
  </ul>
  <p lang="zh-Hant">最低工資：2026 年月薪 29,500 元、時薪 196 元；2027 年 1 月 1 日起調整為月薪 30,900 元、時薪 205 元。結果僅供參考，實際依公司規定與勞動部解釋為準。</p>
  <p lang="en">For monthly pay, the hourly rate is <strong>monthly pay ÷ 240</strong>. Under <a href="https://law.moj.gov.tw/LawClass/LawSingle.aspx?pcode=N0030001&flno=24" rel="noopener">Article 24</a>, weekday overtime pays at least 4/3 of the hourly rate for the first 2 hours and 5/3 for the next 2. Rest-day work pays an extra 1⅓ for hours 1–2, 1⅔ for hours 3–8, and 2⅔ for hours 9–12, counted by actual hours. Public holidays and regular days off follow other rules and are not covered here. Minimum wage is NT$29,500/month or NT$196/hour in 2026, and NT$30,900 or NT$205 from 1 January 2027.</p>
</div>
""",
    """
function minWage(d) { return d >= new Date("2027-01-01") ? { m: 30900, h: 205 } : { m: 29500, h: 196 }; }
TW.bind(() => {
  const basis = document.querySelector('input[name="basis"]:checked').value;
  const pay = TW.val("pay");
  const hourly = basis === "month" ? pay / 240 : pay;
  const wd = Math.max(TW.val("wd") || 0, 0), wdDays = Math.max(TW.val("wdDays") || 0, 0);
  const rd = Math.min(Math.max(TW.val("rd") || 0, 0), 12), rdDays = Math.max(TW.val("rdDays") || 0, 0);
  // weekday: up to 2h/day at 4/3, rest at 5/3 (a day may have at most 4h overtime)
  const first2 = Math.min(wd, 2 * (wdDays || (wd > 0 ? Math.ceil(wd / 4) : 0)));
  const wdPay = hourly * (first2 * 4 / 3 + (wd - first2) * 5 / 3);
  // rest day: hours 1-2 ×4/3, 3-8 ×5/3, 9-12 ×8/3 — paid on top of the monthly salary
  const a = Math.min(rd, 2), b = Math.min(Math.max(rd - 2, 0), 6), c = Math.max(rd - 8, 0);
  const rdPay = hourly * (a * 4 / 3 + b * 5 / 3 + c * 8 / 3) * rdDays;
  const mw = minWage(new Date());
  const below = basis === "month" ? pay < mw.m : pay < mw.h;
  const warn = below ? `<p style="color:var(--accent);font-weight:700">${TW.t("注意：低於目前最低工資（月薪 " + mw.m.toLocaleString() + " 元／時薪 " + mw.h + " 元）", "Warning: below the current minimum wage (NT$" + mw.m.toLocaleString() + "/month, NT$" + mw.h + "/hour)")}</p>` : "";
  document.getElementById("result").innerHTML =
    `<div>${TW.t("加班費合計", "Total overtime pay")}</div><div class="big">${TW.money(wdPay + rdPay)}</div>` +
    `<dl><dt>${TW.t("平日每小時工資", "Hourly rate")}</dt><dd>NT$ ${TW.num(hourly, 2)}</dd>` +
    `<dt>${TW.t("平日加班費", "Weekday overtime")}</dt><dd>${TW.money(wdPay)}</dd>` +
    `<dt>${TW.t("休息日加班費", "Rest-day overtime")}</dt><dd>${TW.money(rdPay)}</dd></dl>` + warn;
});
""",
)

# ---- About & privacy (AdSense needs these) -------------------------------------
page(
    "about", "關於本站", "About", "台灣生活計算機的介紹與聯絡方式。", "About Taiwan Life Calculators.",
    f"""
<div class="card explain">
  <p lang="zh-Hant">台灣生活計算機提供免費、免註冊的日常試算工具，所有計算都在你的瀏覽器中完成，不會上傳你輸入的資料。內容依現行法規整理，僅供參考，重要決定請以主管機關公告或專業人士意見為準。</p>
  <p lang="en">Taiwan Life Calculators offers free everyday calculators with no sign-up. Everything runs in your browser and nothing you type is uploaded. Results are for reference only; check official sources for important decisions.</p>
  {"<p>" + Z("聯絡我們：", "Contact: ") + CONFIG["contact_email"] + "</p>" if CONFIG["contact_email"] else ""}
</div>
""", in_nav=False,
)

page(
    "privacy", "隱私權政策", "Privacy policy", "台灣生活計算機的隱私權政策。", "Privacy policy for Taiwan Life Calculators.",
    f"""
<div class="card explain">
  <h2>{Z("我們收集的資料", "What we collect")}</h2>
  <p lang="zh-Hant">本站所有計算都在你的瀏覽器中執行，你輸入的數字不會傳送到我們的伺服器。本站只會在你的瀏覽器儲存語言偏好。</p>
  <p lang="en">All calculations run in your browser and the numbers you enter are never sent to us. The site only stores your language preference in your browser.</p>
  <h2>{Z("廣告與 Cookie", "Advertising and cookies")}</h2>
  <p lang="zh-Hant">本站可能使用 Google AdSense 等第三方廣告服務。Google 等第三方供應商會使用 Cookie，根據使用者先前造訪本站或其他網站的紀錄放送廣告。使用者可前往 <a href="https://www.google.com/settings/ads" rel="noopener">Google 廣告設定</a> 停用個人化廣告，或前往 <a href="https://www.aboutads.info/choices/" rel="noopener">aboutads.info</a> 停用第三方供應商的 Cookie。詳情請參考 <a href="https://policies.google.com/technologies/ads" rel="noopener">Google 廣告政策</a>。</p>
  <p lang="en">This site may show ads from third parties such as Google AdSense. Google and other vendors use cookies to serve ads based on your previous visits to this and other websites. You can opt out of personalised ads in <a href="https://www.google.com/settings/ads" rel="noopener">Google Ads Settings</a> or opt out of third-party vendor cookies at <a href="https://www.aboutads.info/choices/" rel="noopener">aboutads.info</a>. See <a href="https://policies.google.com/technologies/ads" rel="noopener">how Google uses data in ads</a>.</p>
  <h2>{Z("外部連結", "External links")}</h2>
  <p lang="zh-Hant">本站可能包含贊助連結（例如 Buy Me a Coffee）及其他網站連結，這些網站有各自的隱私權政策。</p>
  <p lang="en">This site may link to other sites, such as Buy Me a Coffee, which have their own privacy policies.</p>
  <p class="hint">{Z("最後更新：", "Last updated: ")}{date.today().isoformat()}</p>
</div>
""", in_nav=False,
)


# --------------------------------------------------------------------------- layout
NAV = {"roc-year": ("民國年換算", "ROC year"), "ping": ("坪數換算", "Ping"), "mortgage": ("房貸試算", "Mortgage"),
       "annual-leave": ("特休天數", "Annual leave"), "overtime": ("加班費", "Overtime")}


def layout(p, prefix):
    is_home = p["slug"] == ""
    nav = "".join(
        f'<a href="{prefix}{q["slug"]}/"{" aria-current=page" if q["slug"] == p["slug"] else ""}>{Z(*NAV[q["slug"]])}</a>'
        for q in PAGES if q["in_nav"]
    )
    url = CONFIG["site_url"] + (p["slug"] + "/" if p["slug"] else "")
    title = f'{p["title_zh"]} | {SITE_ZH}' if not is_home else f"{SITE_ZH} | {SITE_EN}"
    adsense_head = (
        f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={CONFIG["adsense_client"]}" crossorigin="anonymous"></script>'
        if CONFIG["adsense_client"] else "<!-- AdSense: set adsense_client in _build/build.py once approved -->"
    )
    support = (
        f'<div class="card support">{Z("這個工具對你有幫助嗎？請我喝杯咖啡，支持網站持續更新。", "Found this useful? Buy me a coffee to keep the site running.", "p")}'
        f'<a class="kofi" href="https://ko-fi.com/{CONFIG["kofi"]}" rel="noopener" target="_blank">Ko-fi</a></div>'
        if CONFIG["kofi"] else ""
    )
    bmc = (
        f'<script data-name="BMC-Widget" data-cfasync="false" src="https://cdnjs.buymeacoffee.com/1.0.0/widget.prod.min.js" '
        f'data-id="{CONFIG["bmc_id"]}" data-description="Support this site on Buy Me a Coffee" data-message="" '
        f'data-color="#5F7FFF" data-position="Right" data-x_margin="18" data-y_margin="18"></script>'
        if CONFIG["bmc_id"] else ""
    )
    ld = {
        "@context": "https://schema.org",
        "@type": "WebApplication" if not is_home else "WebSite",
        "name": p["title_zh"], "alternateName": p["title_en"],
        "url": url, "inLanguage": ["zh-TW", "en"], "description": p["desc_zh"],
    }
    if not is_home:
        ld.update({"applicationCategory": "UtilitiesApplication", "operatingSystem": "Any",
                   "offers": {"@type": "Offer", "price": "0", "priceCurrency": "TWD"}})
    return f"""<!DOCTYPE html>
<html lang="zh-Hant-TW" data-lang="zh">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#f2f4f9" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0a0f1c" media="(prefers-color-scheme: dark)">
<title>{title}</title>
<meta name="description" content="{p["desc_zh"]} {p["desc_en"]}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{p["title_zh"]}">
<meta property="og:description" content="{p["desc_zh"]}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 24 24%22><rect fill=%22%232f5bea%22 width=%2224%22 height=%2224%22 rx=%226%22/><path d=%22M7 10h10M7 14h10%22 stroke=%22%23fff%22 stroke-width=%222%22 stroke-linecap=%22round%22/></svg>">
<link rel="stylesheet" href="{prefix}assets/style.css">
<script src="{prefix}assets/site.js"></script>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{adsense_head}
</head>
<body>
<header class="site"><div class="wrap">
  <a class="brand" href="{prefix or './'}"><svg class="mark" viewBox="0 0 24 24" aria-hidden="true"><rect width="24" height="24" rx="6"/><path d="M7 10h10M7 14h10" stroke="#fff" stroke-width="2" stroke-linecap="round"/></svg>{Z("台灣生活<span>計算機</span>", "Taiwan Life <span>Calculators</span>")}</a>
  <button class="lang-toggle" type="button" aria-label="切換語言 Switch language"><span class="seg-zh">中</span><span class="seg-en">EN</span></button>
</div></header>
<div class="wrap">
<nav class="tools">{nav}</nav>
<main>
<h1>{Z(p["title_zh"], p["title_en"])}</h1>
<p class="lead">{Z(p["desc_zh"], p["desc_en"])}</p>
{p["body"]}
<div class="ad-slot"><!-- ad unit goes here once AdSense is approved --></div>
{support}
</main>
</div>
<footer class="site"><div class="wrap">
  <a href="{prefix}about/">{Z("關於本站", "About")}</a> · <a href="{prefix}privacy/">{Z("隱私權政策", "Privacy")}</a> · <a href="https://someone7414.github.io/japan-trip-planner/">{Z("日本旅遊預算規劃", "Japan Trip Planner")}</a>
  <p>{Z("計算結果僅供參考，不構成法律或財務建議。", "Results are for reference only and are not legal or financial advice.")}</p>
</div></footer>
{"<script>" + p["script"] + "</script>" if p["script"] else ""}
{bmc}
</body>
</html>
"""


def home():
    cards = "".join(
        f'<a href="{q["slug"]}/"><strong>{Z(q["title_zh"], q["title_en"])}</strong><p>{Z(q["desc_zh"], q["desc_en"])}</p></a>'
        for q in PAGES if q["in_nav"]
    )
    return dict(slug="", title_zh=SITE_ZH, title_en=SITE_EN,
                desc_zh="免費、免註冊的台灣日常試算工具：民國年換算、坪數換算、房貸試算、特休天數與加班費計算。",
                desc_en="Free calculators for everyday life in Taiwan: ROC years, ping, mortgages, annual leave and overtime pay.",
                body=f'<div class="tool-list">{cards}</div>', script="", in_nav=False)


def main():
    for p in PAGES:
        d = os.path.join(ROOT, p["slug"])
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(layout(p, "../"))
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(layout(home(), ""))
    today = date.today().isoformat()
    urls = [CONFIG["site_url"]] + [CONFIG["site_url"] + p["slug"] + "/" for p in PAGES]
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        f.writelines(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls)
        f.write("</urlset>\n")
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {CONFIG['site_url']}sitemap.xml\n")
    print("built", len(PAGES) + 1, "pages")


if __name__ == "__main__":
    main()
