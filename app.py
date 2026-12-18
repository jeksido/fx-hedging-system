import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="大豆期貨避險決策支援系統",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown("""
<style>
/* 網站背景 */
.stApp {
    background-color: #F4F7FB;
    color: #172B4D;
}

/* 側邊導覽列 */
section[data-testid="stSidebar"] {
    background-color: #10243A;
}

section[data-testid="stSidebar"] * {
    color: #FFFFFF;
}

/* 主標題 */
h1, h2, h3 {
    color: #17365D;
    font-family: Arial, sans-serif;
}

/* 數據卡片 */
div[data-testid="stMetric"] {
    background: #FFFFFF;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #E1E8F0;
    box-shadow: 0 4px 12px rgba(0,0,0,0.05);
}

/* 按鈕 */
.stButton > button {
    background-color: #008F75;
    color: white;
    border-radius: 10px;
    border: none;
    font-weight: bold;
}

/* 表格 */
div[data-testid="stDataFrame"] {
    border-radius: 12px;
    overflow: hidden;
}
/* 六大功能選單 */
section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background-color: rgba(255, 255, 255, 0.06);
    padding: 12px 14px;
    border-radius: 10px;
    margin-bottom: 8px;
    transition: background-color 0.2s ease;
}

/* 滑鼠移到選單時 */
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background-color: rgba(32, 201, 151, 0.18);
}

/* 目前選取的功能 */
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
    background-color: rgba(32, 201, 151, 0.25);
    border-left: 3px solid #20C997;
}

/* 側邊欄文字 */
section[data-testid="stSidebar"] div[role="radiogroup"] label p {
    color: #FFFFFF;
    font-weight: 500;
}

.stApp {background:#f4f7f8;color:#173747;}
[data-testid="stHeader"] {background:rgba(255,255,255,.96);}
[data-testid="stMainBlockContainer"] {max-width:1280px;padding-top:2.5rem;}
h1,h2,h3 {color:#10394e;letter-spacing:-.025em;}
.stButton > button, .stDownloadButton > button {border-radius:8px;min-height:44px;font-weight:650;}
.stButton > button {background:#064780;color:white;}
.stButton > button:hover {background:#087c89;color:white;}
div[data-testid="stMetric"] {border:1px solid #e0e9ed;border-radius:12px;box-shadow:0 6px 22px #12384a08;}
.soy-brand {display:flex;align-items:center;gap:12px;padding:16px 0 24px;border-bottom:1px solid #dbe5e9;margin-bottom:26px;color:#12384a;}
.soy-brand b {font-size:22px;letter-spacing:-.6px;}.soy-brand span {font-size:13px;color:#52717e;}
.soy-hero {display:grid;grid-template-columns:1.2fr 1fr;align-items:center;gap:30px;padding:54px 44px;background:linear-gradient(120deg,#fff,#e5f2f4);border:1px solid #e0e9ed;border-radius:20px;}
.soy-hero h1 {font-size:clamp(26px,3.5vw,48px);line-height:1.28;margin:16px 0;color:#10394e;}.soy-hero h1 span {white-space:nowrap;}.soy-hero p {color:#486675;font-size:17px;line-height:1.8;}
.soy-eyebrow {color:#087e82;font-size:12px;font-weight:800;letter-spacing:2px;}
.soy-hero svg {width:100%;height:auto;}
.soy-strip {display:grid;grid-template-columns:repeat(3,1fr);background:#064780;color:white;border-radius:12px;padding:28px;margin:28px 0 50px;gap:22px;}.soy-strip b {display:block;font-size:19px;color:white;}.soy-strip span {font-size:13px;color:#d5eaf7;}
.soy-section {text-align:center;margin:40px 0 24px;}.soy-section h2 {font-size:32px;}.soy-section p {color:#607782;}
.soy-features {display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-bottom:24px;}.soy-feature {background:white;border:1px solid #e0e9ed;border-radius:14px;padding:28px;}.soy-feature strong {color:#087e82;font-size:24px;}.soy-feature h3 {font-size:21px;margin:12px 0;}.soy-feature p {color:#526e7c;line-height:1.7;}
@media(max-width:700px){.soy-hero{grid-template-columns:1fr;padding:28px 22px;gap:12px}.soy-strip,.soy-features{grid-template-columns:1fr}.soy-brand span{display:none}.soy-hero svg{max-height:220px}.soy-section h2{font-size:25px}}
/* Hide Streamlit keyboard hints, not validation messages. */
[data-testid="stInputInstructions"] {display:none !important;}
[data-testid="stNumberInput"]:has(input[aria-invalid="true"]) [data-baseweb="input"] {border:1px solid #c62828 !important;}
[data-testid="stNumberInput"]:has(input[aria-invalid="true"]) [data-testid="stWidgetLabel"]::after {content:"❗";color:#c62828;margin-left:6px;}
</style>
""", unsafe_allow_html=True)

from supabase import create_client, Client
import yfinance as yf
import plotly.graph_objects as go
import numpy as np
import pandas as pd
import requests
import math
from datetime import datetime, date


# =====================================================
# 系統常數
# =====================================================
SOYBEAN_TICKER = "ZS=F"
CONTRACT_BUSHELS = 5000
BUSHELS_PER_METRIC_TON = 36.7437
CONTRACT_METRIC_TONS = CONTRACT_BUSHELS / BUSHELS_PER_METRIC_TON


# =====================================================
# Supabase 資料庫連線（沿用舊專案設定）
# =====================================================
@st.cache_resource
def init_connection():
    """初始化 Supabase 連線。若尚未設定 secrets，系統仍可使用行情功能。"""
    url = st.secrets["supabase"]["url"]
    key = st.secrets["supabase"]["key"]
    return create_client(url, key)


try:
    supabase: Client = init_connection()
    SUPABASE_READY = True
    SUPABASE_ERROR = None
except Exception as exc:
    supabase = None
    SUPABASE_READY = False
    SUPABASE_ERROR = exc

import hashlib
import hmac
import os


def _verify_credentials(email: str, password: str) -> bool:
    expected_email = ""
    expected_password = ""
    expected_hash = ""
    try:
        auth_cfg = st.secrets.get("auth", {})
        expected_email = str(auth_cfg.get("email", "")).strip().lower()
        expected_password = str(auth_cfg.get("password", ""))
        expected_hash = str(auth_cfg.get("password_sha256", "")).strip().lower()
    except Exception:
        pass

    expected_email = expected_email or os.getenv("APP_EMAIL", "").strip().lower()
    expected_password = expected_password or os.getenv("APP_PASSWORD", "")
    expected_hash = expected_hash or os.getenv("APP_PASSWORD_SHA256", "").strip().lower()

    if not expected_email or (not expected_password and not expected_hash):
        return False

    email_ok = hmac.compare_digest(email.strip().lower(), expected_email)
    if expected_hash:
        input_hash = hashlib.sha256(password.encode("utf-8")).hexdigest().lower()
        pwd_ok = hmac.compare_digest(input_hash, expected_hash)
    else:
        pwd_ok = hmac.compare_digest(password, expected_password)
    return email_ok and pwd_ok


def render_login_gate():
    if st.session_state.get("logged_in"):
        return

    st.title("🌱 大豆期貨避險決策支援系統 — 登入")
    with st.form("login_form"):
        email = st.text_input("帳號 / Email")
        password = st.text_input("密碼", type="password")
        submitted = st.form_submit_button("登入")

    if submitted:
        if _verify_credentials(email, password):
            st.session_state.logged_in = True
            st.session_state.auth_email = email.strip()
            st.rerun()
        else:
            st.error("帳號或密碼錯誤，或尚未設定 Secrets / 環境變數。")

    st.stop()


render_login_gate()

# =====================================================
# 大豆行情資料
# =====================================================
@st.cache_data(ttl=900, show_spinner=False)
def fetch_soybean_futures(period: str, interval: str) -> pd.DataFrame:
    """從 Yahoo Finance 下載 CBOT 大豆期貨代理行情。"""
    data = yf.download(
        SOYBEAN_TICKER,
        period=period,
        interval=interval,
        auto_adjust=False,
        progress=False,
        threads=False,
    )

    if data is None or data.empty:
        return pd.DataFrame()

    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    data = data.reset_index()
    date_col = "Datetime" if "Datetime" in data.columns else "Date"
    data = data.rename(columns={date_col: "日期"})
    data["日期"] = pd.to_datetime(data["日期"], errors="coerce")

    numeric_cols = ["Open", "High", "Low", "Close", "Adj Close", "Volume"]
    for col in numeric_cols:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors="coerce")

    return data.dropna(subset=["日期", "Close"]).sort_values("日期")


def cents_per_bushel_to_usd_per_ton(price_cents: float) -> float:
    """將美分／蒲式耳換算為美元／公噸。"""
    return (price_cents / 100.0) * BUSHELS_PER_METRIC_TON


def annualized_volatility(close: pd.Series, periods_per_year: int = 252) -> float:
    """使用對數報酬率估算年化歷史波動率。"""
    returns = np.log(close / close.shift(1)).dropna()
    if len(returns) < 2:
        return float("nan")
    return float(returns.std() * np.sqrt(periods_per_year))


def show_database_status(compact: bool = False):
    """顯示資料庫連線狀態。"""
    if SUPABASE_READY:
        (st.sidebar if compact else st).success("資料庫：已連線")
    elif compact:
        st.sidebar.warning("資料庫：未連線（行情模組仍可使用）")
    else:
        st.info("目前未連線 Supabase；第一階段行情功能不受影響。")


# USDA NASS 月均農民收取價格（非特定交貨點每日現貨報價）
USDA_CSV_URL = "https://www.ers.usda.gov/media/5218/all-tables-oil-crops-yearbook.csv?v=48209"


USDA_MONTHLY_PAGE = "https://esmis.nal.usda.gov/publication/agricultural-prices"

def parse_nass_monthly(text):
    """Parse only the national wheat/corn/soybean calendar-month table."""
    import re
    import calendar
    heading = re.compile(r"Prices Received for All Wheat, Corn, and Soybeans by Month\s*[-–]\s*United States:\s*(\d{4})\s+with Comparisons", re.I)
    for match in reversed(list(heading.finditer(text))):
        block = text[match.end():match.end()+6500]
        lines = block.splitlines()
        header = next((i for i,l in enumerate(lines[:12]) if 'All wheat' in l and 'Corn' in l and 'Soybeans' in l), None)
        if header is None: continue
        yearline = next((l for l in lines[header+1:header+5] if len(re.findall(r'\b20\d{2}\b',l)) == 9), None)
        if not yearline: continue
        years = [int(m.group()) for m in re.finditer(r'\b20\d{2}\b',yearline)]
        if years != list(range(int(match.group(1))-2,int(match.group(1))+1))*3: continue
        positions = [m.end() for m in re.finditer(r'\b20\d{2}\b',yearline)]
        rows=[]; seen=set()
        for line in lines[header+1:]:
            m = re.match(r'^\s*([A-Za-z]+)\s*\.*\s*:',line)
            if not m or m.group(1) not in list(calendar.month_name)[1:]: continue
            month=list(calendar.month_name).index(m.group(1))
            if month in seen: break
            seen.add(month)
            for val in re.finditer(r'\d+\.\d+',line[m.end():]):
                end=m.end()+val.end(); idx=min(range(9),key=lambda i:abs(positions[i]-end))
                if abs(positions[idx]-end)>5: raise ValueError('USDA 月報欄位對齊異常')
                if idx>=6:
                    price=float(val.group())
                    if not 0<price<100: raise ValueError('USDA 大豆價格異常')
                    rows.append((pd.Timestamp(years[idx],month,1),price*100))
            if len(seen)==12: break
        frame=pd.DataFrame(rows,columns=['日期','現貨價格'])
        if len(seen)==12 and len(frame)>=24 and not frame['日期'].duplicated().any():
            return frame.sort_values('日期').reset_index(drop=True)
    raise ValueError('USDA 月報表格格式已變更，無法安全辨識大豆價格。')

@st.cache_data(ttl=86400, show_spinner=False)
def fetch_nass_monthly():
    from html.parser import HTMLParser
    from urllib.parse import urljoin, urlparse
    class Links(HTMLParser):
        def __init__(self): super().__init__(); self.urls=[]
        def handle_starttag(self, tag, attrs):
            if tag=='a':
                href=dict(attrs).get('href') or ''
                u=urljoin(USDA_MONTHLY_PAGE,href)
                if urlparse(u).hostname=='esmis.nal.usda.gov' and '/release-files/' in u and urlparse(u).path.lower().endswith('.txt') and u not in self.urls: self.urls.append(u)
    response=requests.get(USDA_MONTHLY_PAGE,timeout=20); response.raise_for_status()
    links=Links(); links.feed(response.text)
    if not links.urls: raise ValueError('找不到 USDA 月報文字檔')
    report=requests.get(links.urls[0],timeout=25); report.raise_for_status()
    frame=parse_nass_monthly(report.text)
    return frame, links.urls[0], datetime.now().isoformat(timespec='seconds')

@st.cache_data(ttl=86400, show_spinner=False)
def fetch_usda_spot(first_year):
    """USDA ERS 公開年鑑 CSV：美國大豆月度農場價格。"""
    from io import BytesIO
    from pathlib import Path
    local = Path(__file__).with_name("OilCropsAllTables.csv")
    if not local.exists():
        local = Path(__file__).with_name("OilCropsAllTables (1).csv")
    if local.exists():
        data = pd.read_csv(local, encoding="utf-8-sig", low_memory=False)
    else:
        response = requests.get(USDA_CSV_URL, timeout=90)
        response.raise_for_status()
        data = pd.read_csv(BytesIO(response.content), encoding="utf-8-sig", low_memory=False)
    data.columns = data.columns.str.strip().str.lower()
    required = {"commodity_desc", "attribute_desc", "timeperiod_desc", "marketing_year", "amount", "unit_desc", "geography_desc", "table_number", "my_definition"}
    if not required.issubset(data.columns):
        raise ValueError("USDA CSV 欄位格式已變更，請檢查官方年鑑。")
    def norm(col):
        return data[col].astype(str).str.strip().str.lower()
    # Table 34: calendar-year monthly US farm prices, dollars/bushel.
    mask = (norm("commodity_desc").eq("soybeans") &
            norm("geography_desc").eq("united states") &
            norm("attribute_desc").eq("received by u.s. farmers") &
            norm("unit_desc").eq("dollars/bushel") &
            norm("table_number").eq("34") &
            norm("my_definition").eq("january–december"))
    data = data.loc[mask].copy()
    months = {m.lower(): i for i,m in enumerate(["January","February","March","April","May","June","July","August","September","October","November","December"],1)}
    months.update({m[:3]: i for m,i in list(months.items())})
    def month_date(row):
        import re
        text = str(row["timeperiod_desc"]).strip().lower()
        match = re.fullmatch(r"([a-z]+)\.?[ ,/-]*(\d{4})?", text)
        if not match or match.group(1) not in months:
            return pd.NaT
        month = months[match.group(1)]
        year_match = re.search(r"\d{4}", str(row["marketing_year"]))
        if match.group(2):
            year = int(match.group(2))
        elif year_match:
            year = int(year_match.group())
            # 美國大豆作物年度為 9 月至次年 8 月。
            if month < 9 and re.search(r"[/–-]", str(row["marketing_year"])):
                year += 1
        else:
            return pd.NaT
        return pd.Timestamp(year=year, month=month, day=1)
    data["日期"] = data.apply(month_date, axis=1) if not data.empty else pd.Series(dtype="datetime64[ns]")
    data["現貨價格"] = pd.to_numeric(data["amount"].astype(str).str.replace(",", "", regex=False), errors="coerce") * 100
    data = data.dropna(subset=["日期", "現貨價格"])
    data = data[(data["現貨價格"] > 0) & (data["日期"] >= pd.Timestamp(first_year,1,1))]
    if data.empty:
        raise ValueError("公開年鑑未找到符合條件的月度農場價格；請確認 USDA 資料格式。")
    if (data.groupby("日期")["現貨價格"].nunique() > 1).any():
        raise ValueError("USDA 同月有多組不同價格，為避免混用資料已停止回測。")
    base = data[["日期", "現貨價格"]].drop_duplicates("日期")
    supplement = Path(__file__).with_name("usda_soybean_monthly_2026.csv")
    if supplement.exists():
        extra = pd.read_csv(supplement, encoding="utf-8-sig")
        if not {"month", "price_usd_per_bushel"}.issubset(extra.columns):
            raise ValueError("2026 補充 CSV 欄位須為 month,price_usd_per_bushel。")
        extra["日期"] = pd.to_datetime(extra["month"], format="%Y-%m", errors="coerce")
        extra["現貨價格"] = pd.to_numeric(extra["price_usd_per_bushel"], errors="coerce") * 100
        if extra[["日期", "現貨價格"]].isna().any().any() or (extra["現貨價格"] <= 0).any() or not np.isfinite(extra["現貨價格"]).all():
            raise ValueError("2026 補充 CSV 含無效月份或價格。")
        if (extra.groupby("日期")["現貨價格"].nunique() > 1).any():
            raise ValueError("補充 CSV 同月價格不一致。")
        # 年鑑已有月份優先保留；補充檔只填缺少的月份。
        base = pd.concat([base, extra[["日期", "現貨價格"]]], ignore_index=True).drop_duplicates("日期", keep="first")
    fallback_latest = base["日期"].max()
    try:
        live, source, checked = fetch_nass_monthly()
        if live['日期'].max() < fallback_latest:
            raise ValueError('官方月報早於本地備援資料')
        # 官方月報優先更新 2026 起的補充月份；年鑑歷史保留。
        live = live[live['日期'] >= pd.Timestamp(2026,1,1)]
        base = pd.concat([live, base], ignore_index=True).drop_duplicates('日期',keep='first')
        status = {'ok':True,'source':source,'checked':checked}
    except Exception as exc:
        status = {'ok':False,'message':str(exc)}
    result=base[base["日期"] >= pd.Timestamp(first_year,1,1)].sort_values("日期").reset_index(drop=True)
    result.attrs['usda_status']=status
    return result


# =====================================================
# 側邊欄導覽
# =====================================================

st.sidebar.markdown("""
<div style="padding:16px 4px 22px 4px;">
<div style="font-size:28px;font-weight:800;color:#FFFFFF;letter-spacing:1px;">🌱 SoyHedge</div>
<div style="font-size:12px;color:#8FE3CF;margin-top:6px;letter-spacing:1.5px;">FINANCIAL RISK MANAGEMENT</div>
<div style="font-size:13px;color:#CBD5E1;margin-top:14px;line-height:1.8;">大豆期貨避險決策支援系統<br>Financial Technology Platform</div>
</div>
""", unsafe_allow_html=True)
# 每次點擊導覽項目都收合（包含重複點擊目前選取的項目）。
menu = st.sidebar.radio(
    "請選擇模組：",
    [
        "0. 系統首頁",
        "1. 大豆期貨行情儀表板",
        "2. 大豆採購曝險管理",
        "3. 期貨避險試算器",
        "4. 情境分析",
        "5. 歷史回測",
    ],
    key="soy_navigation",
)
# 使用父頁面的事件委派，避免 Streamlit rerun 後監聽器失效。
# radio 的 on_change 不會在再次點擊同一選項時觸發，因此監聽實際 click。
components.html("""<script>
(function () {
  try {
    const w = window.parent;
    const d = w.document;
    const key = '__soyhedgeNavigationCollapse';
    const previous = w[key];
    if (previous) return;
    const state = {timer: null, handler: null};
    function closeSidebar(attempt) {
      const sidebar = d.querySelector('[data-testid="stSidebar"]');
      if (!sidebar || sidebar.getAttribute('aria-expanded') === 'false') return;
      const rect = sidebar.getBoundingClientRect();
      if (rect.width <= 0 || rect.right <= 0) return;
      const button = sidebar.querySelector(
        '[data-testid="stSidebarCollapseButton"] button, button[data-testid="stSidebarCollapseButton"], button[aria-label="Close sidebar"], button[title="Close sidebar"]'
      );
      if (button) {
        button.click();
        state.timer = null;
      } else if (attempt < 12) {
        state.timer = w.setTimeout(function () { closeSidebar(attempt + 1); }, 80);
      }
    }
    state.handler = function (event) {
      const target = event.target;
      if (!target || !target.closest) return;
      const label = target.closest('[data-testid="stSidebar"] [role="radiogroup"] label');
      if (!label || !/^\\s*[0-5]\\./.test(label.textContent || '')) return;
      if (state.timer) w.clearTimeout(state.timer);
      // 等原本 radio 的點擊事件完成，再收合；不攔截 Streamlit 導覽。
      state.timer = w.setTimeout(function () { closeSidebar(0); }, 60);
    };
    w[key] = state;
    d.addEventListener('click', state.handler, true);
  } catch (error) {
    // 若瀏覽器限制 iframe 存取，保留原生選單操作。
  }
})();
</script>""", height=0, width=0)

st.sidebar.markdown("---")
show_database_status(compact=True)

st.sidebar.caption(f"👤 登入帳號：{st.session_state.get('auth_email', '')}")
if st.sidebar.button("登出", use_container_width=True):
    st.session_state.logged_in = False
    st.session_state.auth_email = ""
    st.rerun()

st.sidebar.caption("資料代碼：ZS=F｜行情可能延遲，僅供專題研究使用。")


# =====================================================
# 模組 0：系統首頁
# =====================================================
# Keep editable inputs across conditional page navigation (not database storage).
for _key in list(st.session_state.keys()):
    if _key.startswith("keep_") or _key in {p+n for p in ("scenario_", "backtest_") for n in ("slip","rolls","spread","fee","initial","maintenance","rate","region","quality")}:
        st.session_state[_key] = st.session_state[_key]
if st.session_state.pop("clear_exposure_draft", False):
    for _key in ("keep_724","keep_726","keep_728","keep_732","keep_734","keep_736"):
        st.session_state.pop(_key, None)

def practical_inputs(prefix):
    # Widget keys are page-specific; the saved snapshot is independent of widget cleanup.
    def default(name, value):
        st.session_state.setdefault(prefix+name, value)
        return {}

    st.markdown("#### 實務交易與採購參數")
    a,b,c=st.columns(3)
    with a:
        slip=st.number_input("每次成交滑價（美分／蒲式耳）",min_value=0.0,key=prefix+"slip",**default("slip",0.0))
        rolls=st.number_input("每次避險換月次數",min_value=0,step=1,key=prefix+"rolls",**default("rolls",0))
        spread=st.number_input("每次換月淨價差成本（美分／蒲式耳，可負）",step=0.01,key=prefix+"spread",**default("spread",0.0))
        fee=st.number_input("每次換月每口額外手續費（美元）",min_value=0.0,key=prefix+"fee",**default("fee",0.0))
    with b:
        initial=st.number_input("每口初始保證金（美元）",min_value=0.0,key=prefix+"initial",**default("initial",3000.0))
        maintenance=st.number_input("每口維持保證金（美元）",min_value=0.0,key=prefix+"maintenance",**default("maintenance",2500.0))
        rate=st.number_input("保證金年資金成本率（%）",min_value=0.0,key=prefix+"rate",**default("rate",0.0))
    with c:
        region=st.number_input("地區價差（美分／蒲式耳）",step=0.01,key=prefix+"region",**default("region",0.0))
        quality=st.number_input("品質價差（美分／蒲式耳）",step=0.01,key=prefix+"quality",**default("quality",0.0))
    st.caption("保證金為自行輸入的示例，非交易所即時標準。換月價差為相對連續期貨代理的額外淨調整，避免重複計入已反映的價差。")
    values = dict(slip=slip,rolls=rolls,spread=spread,fee=fee,initial=initial,maintenance=maintenance,rate=rate,region=region,quality=quality)
    issue = practical_issue(values)
    if issue:
        st.error(issue, icon="❗")
    return values


def practical_issue(p):
    if any(not math.isfinite(v) for v in p.values()):
        return "請輸入有效的有限數字。"
    if p['initial'] <= 0 or p['maintenance'] > p['initial']:
        return "初始保證金須大於零，且不得低於維持保證金。"
    if any(p[k] < 0 for k in ('slip','rolls','fee','maintenance','rate')):
        return "滑價、換月次數、手續費、維持保證金及資金成本率不得為負數。"
    return ""


def cost_breakdown(r, n):
    p = r['practical']; qty = r['quantity'] * BUSHELS_PER_METRIC_TON if r['unit']=='公噸' else r['quantity']
    sc, rc, fc = practical_cost(p, r['horizon'])
    return [("一般來回交易手續費", n*r['transaction_cost']), ("成交滑價（含換月）", n*sc),
            ("換月淨價差成本", n*p['rolls']*p['spread']*CONTRACT_BUSHELS/100),
            ("換月額外手續費", n*p['rolls']*p['fee']), ("保證金資金成本", n*fc),
            ("地區價差", qty*p['region']/100), ("品質價差", qty*p['quality']/100)]



def practical_cost(p, months):
    return (2*p['slip']*(1+p['rolls'])*CONTRACT_BUSHELS/100,
            p['rolls']*(p['spread']*CONTRACT_BUSHELS/100+p['fee']),
            p['initial']*p['rate']/100*months/12)


def daily_margin(prices, n, initial, maintenance):
    if maintenance>initial or initial<=0:
        raise ValueError("初始保證金須大於零且不低於維持保證金。")
    balance=n*initial; cumulative=0.; rows=[]; prev=None
    for day,price in prices:
        pnl=0. if prev is None else n*CONTRACT_BUSHELS*(price-prev)/100
        balance+=pnl
        call=max(0.,n*initial-balance) if balance<n*maintenance else 0.
        balance+=call; cumulative+=call
        rows.append(dict(日期=day,結算價格=price,每日損益=pnl,追加保證金=call,保證金餘額=balance,累計追加=cumulative))
        prev=price
    return pd.DataFrame(rows)


def build_hedge_pdf(result):
    from io import BytesIO
    from xml.sax.saxutils import escape
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.graphics.shapes import Drawing, Line, String, PolyLine
    from pathlib import Path
    font_path = Path('/usr/share/fonts/truetype/arphic/uming.ttc')
    if not font_path.is_file():
        raise RuntimeError('缺少 PDF 中文字型：請在 GitHub 專案根目錄的 packages.txt 加入 fonts-arphic-uming 並重新部署。')
    font = 'EmbeddedUMingTW'
    if font not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont(font, str(font_path), subfontIndex=2))
    navy=colors.HexColor('#17365D'); teal=colors.HexColor('#087F8C')
    styles={k:ParagraphStyle(k,fontName=font,fontSize=s,leading=s+5,textColor=navy,spaceAfter=8,wordWrap='CJK') for k,s in [('title',22),('heading',15),('body',11)]}
    p=lambda t,k='body': Paragraph(escape(str(t)),styles[k])
    def table(rows,widths):
        t=Table(rows,colWidths=widths,repeatRows=1)
        t.setStyle(TableStyle([('FONTNAME',(0,0),(-1,-1),font),('FONTSIZE',(0,0),(-1,-1),10),('BACKGROUND',(0,0),(-1,0),navy),('TEXTCOLOR',(0,0),(-1,0),colors.white),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F1F5F9')]),('BOTTOMPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7),('VALIGN',(0,0),(-1,-1),'MIDDLE')]))
        return t
    def chart(series, labels, unit):
        d=Drawing(490,180); x0,y0,w,h=52,32,420,112
        vals=[float(v) for _,vs in series for v in vs]; low,high=min(vals),max(vals)
        if high==low: high=low+1
        palette=[teal,navy,colors.HexColor('#D97706'),colors.HexColor('#7C3AED')]
        for j in range(5):
            y=y0+h*j/4; v=low+(high-low)*j/4
            d.add(Line(x0,y,x0+w,y,strokeColor=colors.HexColor('#DCE4ED'))); d.add(String(x0-5,y-3,f'{v:,.0f}',fontName=font,fontSize=8,textAnchor='end'))
        for i,(name,vs) in enumerate(series):
            col=palette[i%len(palette)]; pts=[(x0+w*j/max(1,len(vs)-1),y0+h*(float(v)-low)/(high-low)) for j,v in enumerate(vs)]
            if len(pts)>1: d.add(PolyLine(pts,strokeColor=col,strokeWidth=1.5))
            d.add(String(x0+(i%4)*105,160-(i//4)*12,name,fontName=font,fontSize=9,fillColor=col))
        d.add(String(0,174,unit,fontName=font,fontSize=9)); d.add(String(x0,14,str(labels[0]),fontName=font,fontSize=9)); d.add(String(x0+w,14,str(labels[-1]),fontName=font,fontSize=9,textAnchor='end'))
        return d
    r=result; prices=r['prices']; detail=r['detail']; summary=r['summary']; winner=r['winner']; search=r['search']; n=int(winner['期貨口數']); base=detail.drop_duplicates('採購月份'); months=prices['月份'].astype(str).tolist()
    story=[p('大豆期貨避險決策報告','title'),p('歷史樣本分析｜USDA ERS × CBOT 期貨代理行情'),p('一、採購資訊與推薦策略','heading'),table([['項目','本次設定／結果'],['採購數量',f"{r['quantity']:,.2f} {r['unit']}"],['提前避險',f"{r['horizon']} 個月；{r['frequency']}"],['每口來回交易成本',f"US$ {r['transaction_cost']:,.2f}"],['資料期間',f'{months[0]} 至 {months[-1]}'],['有效採購月份',str(len(base))],['推薦期貨口數',str(n)],['實際避險比例',f"{winner['實際覆蓋率']:.2%}"],['歷史避險有效性',f"{winner['避險有效性']:.2%}" if pd.notna(winner['避險有效性']) else '不適用（基準變異數為零）'],['推薦成本標準差',f"US$ {winner['成本標準差']:,.2f}"]],[165,325]),Spacer(1,12),p('二、市場價格與基差','heading'),p(f"最新配對基差 {prices.iloc[-1]['基差']:+.2f}；平均基差 {prices['基差'].mean():+.2f} 美分／蒲式耳。"),chart([('現貨',prices['現貨價格']),('期貨',prices['期貨價格'])],months,'美分／蒲式耳'),PageBreak(),p('三、基差走勢與策略比較','heading'),chart([('基差',prices['基差'])],months,'美分／蒲式耳')]
    rows=[['目標比例','實際比例','口數','平均成本 USD','標準差 USD']]
    for _,g in summary.iterrows(): rows.append([f"{g['目標避險比例']:.2%}",f"{g['平均實際避險比例']:.2%}",f"{g['平均期貨口數']:.0f}",f"{g['平均有效採購成本']:,.2f}",f"{g['成本標準差']:,.2f}"])
    story += [table(rows,[85,85,50,135,135]),Spacer(1,10),p('最佳比例搜尋：0% 至 100%，每 1% 一格。'),chart([('成本標準差',search['成本標準差'])],['0%','100%'],'美元'),p('四、決策建議與限制','heading'),p(f'本次歷史樣本建議買進 {n} 口大豆期貨，以降低採購成本波動。推薦排除實際覆蓋率超過 100% 的策略；整數口數可能使目標與實際比例不同。'),p('USDA 為美國農場月均價格，非實際採購報價；Yahoo Finance ZS=F 為連續期貨代理，換月、滑價、保證金資金成本及現貨升貼水為使用者假設，非實際成交紀錄；每日結算資金模擬獨立於月均回測。結果為樣本內最佳化，不保證未來績效。資料公布可能延遲或修訂。'),p('資料來源：USDA ERS Oil Crops Yearbook；USDA NASS Agricultural Prices（官方月報／備援 CSV）；Yahoo Finance ZS=F。')]
    if r.get('practical'):
        v=r['practical']; sc,rc,fc=practical_cost(v,r['horizon'])
        story += [PageBreak(),p('五、實務交易成本與資金假設','heading'),table([['項目','設定／每口美元'],['每次滑價',f"{v['slip']:.2f} 美分／蒲式耳"],['換月次數',str(v['rolls'])],['滑價總成本',f'{sc:,.2f}'],['換月淨調整成本',f'{rc:,.2f}'],['保證金資金成本',f'{fc:,.2f}'],['初始／維持保證金',f"{v['initial']:,.2f} / {v['maintenance']:,.2f}"],['地區／品質價差',f"{v['region']:+.2f} / {v['quality']:+.2f} 美分／蒲式耳"]],[165,325]),p('保證金本金不是採購成本；資金成本以初始保證金及持有期間估算，不含追加保證金利息。每日結算另行模擬，不與月均價格回測混合。')]
        _rows = cost_breakdown(r,n)
        story += [Spacer(1,12),p('推薦策略每次採購成本明細','heading'),table([['成本項目','美元']]+[[k,f'{v:,.2f}'] for k,v in _rows]+[['額外成本合計',f'{sum(v for _,v in _rows):,.2f}']],[290,200]),p('地區及品質價差已計入現貨成本，不得重複加計。')]
    buf=BytesIO(); SimpleDocTemplate(buf,pagesize=A4,leftMargin=50,rightMargin=50,topMargin=40,bottomMargin=40).build(story); return buf.getvalue()

if menu == "0. 系統首頁":
    st.markdown("""
<div class="soy-brand"><b>🌱 SoyHedge</b></div>
<div class="soy-hero"><div><div class="soy-eyebrow">MARKET INTELLIGENCE · RISK MANAGEMENT</div><h1><span>精準避險</span><br><span>讓未來更可控</span></h1><p>大豆期貨避險決策支援系統，整合 USDA 現貨價格、CBOT 期貨行情與歷史回測，協助企業以數據管理採購風險。</p></div>
<svg viewBox="0 0 420 300" xmlns="http://www.w3.org/2000/svg" aria-label="金融分析示意圖"><rect x="35" y="30" width="350" height="240" rx="22" fill="#fff" stroke="#c8dfe5"/><path d="M65 225H355M65 175H355M65 125H355M65 75H355" stroke="#e1edf0"/><rect x="85" y="175" width="32" height="50" rx="5" fill="#b9dce5"/><rect x="140" y="145" width="32" height="80" rx="5" fill="#85c2d4"/><rect x="195" y="160" width="32" height="65" rx="5" fill="#b9dce5"/><rect x="250" y="105" width="32" height="120" rx="5" fill="#4b9dbb"/><rect x="305" y="75" width="32" height="150" rx="5" fill="#087e82"/><path d="M80 165L155 115L210 135L265 75L330 50" fill="none" stroke="#064780" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><circle cx="330" cy="50" r="7" fill="#064780"/></svg></div>
""", unsafe_allow_html=True)
    def navigate(target):
        st.session_state['soy_navigation']=target
    a,b=st.columns(2)
    a.button("開始避險分析 →",on_click=navigate,args=("5. 歷史回測",),use_container_width=True)
    b.button("查看市場行情 →",on_click=navigate,args=("1. 大豆期貨行情儀表板",),use_container_width=True)
    st.markdown("""
<div class="soy-strip"><div><b>01　市場行情</b><span>掌握期貨與現貨價格</span></div><div><b>02　智慧避險</b><span>歷史成本波動最佳化</span></div><div><b>03　決策報告</b><span>一鍵輸出分析 PDF</span></div></div>
<div class="soy-section"><h2>三大核心能力，為企業採購風險把關</h2><p>從市場觀察到策略評估，讓決策有數據依據。</p></div>
<div class="soy-features"><div class="soy-feature"><strong>01</strong><h3>市場數據分析</h3><p>整合 USDA 月度現貨及 CBOT 期貨代理行情，觀察市場與基差。</p></div><div class="soy-feature"><strong>02</strong><h3>智慧避險決策</h3><p>比較不同期貨口數與歷史成本波動，辨識超額避險風險。</p></div><div class="soy-feature"><strong>03</strong><h3>專業決策報告</h3><p>將採購設定、推薦策略、圖表及研究限制整理為 PDF。</p></div></div>
""",unsafe_allow_html=True)
    st.info(
        "本系統整合大豆期貨行情、採購曝險管理、避險口數試算、價格情境分析與歷史回測，協助企業比較不同期貨避險策略。"
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("研究標的", "CBOT 大豆期貨")
    with col2:
        st.metric("核心避險方式", "多頭期貨避險")
    with col3:
        st.metric("標準合約規模", f"{CONTRACT_BUSHELS:,} 蒲式耳")

    st.markdown(
        f"""
        ### 使用情境
        大豆採購企業預計在未來買入大豆，若擔心價格上漲，可先買進大豆期貨，
        並在實際採購時賣出期貨平倉，以期貨損益抵銷部分現貨採購成本變動。

        ### 系統功能流程
        1. 查詢大豆期貨與後續現貨資料
        2. 建立大豆採購曝險
        3. 設定避險比例與計算期貨口數
        4. 比較不避險、部分避險與完全避險
        5. 進行情境分析、基差分析與歷史回測

        ### 單位基準
        - 期貨報價：美分／蒲式耳
        - 每口合約：{CONTRACT_BUSHELS:,} 蒲式耳
        - 約當公噸：{CONTRACT_METRIC_TONS:,.2f} 公噸／口
        """
    )

    st.warning("本系統為教學與專題研究用途，不構成交易或投資建議。")


# =====================================================
# 模組 1：大豆期貨行情儀表板
# =====================================================
elif menu == "1. 大豆期貨行情儀表板":
    st.markdown("""
<div style="background:linear-gradient(120deg,#10243A,#176B68);padding:28px 34px;border-radius:16px;margin-bottom:22px;">
<p style="color:#8FE3CF;font-size:13px;font-weight:600;">MARKET INTELLIGENCE</p>
<h2 style="color:white;font-size:30px;margin:8px 0;">📈 大豆期貨行情儀表板</h2>
<p style="color:#DCECE9;font-size:14px;">CBOT Soybean Futures | Real-time Market Dashboard</p>
</div>
""", unsafe_allow_html=True)

    st.caption("資料來源：Yahoo Finance｜ZS=F 為 CBOT 大豆期貨行情代理資料，行情可能延遲。")
    c1, c2 = st.columns(2)
    with c1:
        period_label = st.selectbox(
            "查詢期間",
            ["3 個月", "6 個月", "1 年", "2 年", "5 年", "最長期間"],
            index=2,
         key="keep_578")
    with c2:
        chart_type = st.selectbox("圖表類型", ["K 線圖", "收盤價折線圖"], key="keep_584")

    period_map = {
        "3 個月": "3mo",
        "6 個月": "6mo",
        "1 年": "1y",
        "2 年": "2y",
        "5 年": "5y",
        "最長期間": "max",
    }

    try:
        with st.spinner("正在取得大豆期貨行情..."):
            soybean_df = fetch_soybean_futures(period_map[period_label], "1d")
    except Exception as exc:
        soybean_df = pd.DataFrame()
        st.error(f"行情下載失敗：{exc}")

    if soybean_df.empty:
        st.warning(
            "目前未取得 ZS=F 行情。請稍後重試並確認部署環境可連線至 Yahoo Finance。"
        )
    else:
        latest = soybean_df.iloc[-1]
        previous = soybean_df.iloc[-2] if len(soybean_df) >= 2 else latest
        latest_close = float(latest["Close"])
        previous_close = float(previous["Close"])
        change = latest_close - previous_close
        change_pct = change / previous_close * 100 if previous_close else 0.0
        usd_per_ton = cents_per_bushel_to_usd_per_ton(latest_close)
        vol = annualized_volatility(soybean_df["Close"])

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("最新收盤價", f"{latest_close:,.2f} 美分/蒲式耳", f"{change_pct:+.2f}%")
        m2.metric("換算價格", f"{usd_per_ton:,.2f} 美元/公噸")
        m3.metric("年化歷史波動率", "--" if np.isnan(vol) else f"{vol:.2%}")
        m4.metric("資料日期", latest["日期"].strftime("%Y-%m-%d"))

        if chart_type == "K 線圖":
            fig = go.Figure(
                data=[
                    go.Candlestick(
                        x=soybean_df["日期"],
                        open=soybean_df["Open"],
                        high=soybean_df["High"],
                        low=soybean_df["Low"],
                        close=soybean_df["Close"],
                        name="大豆期貨",
                    )
                ]
            )
        else:
            fig = go.Figure(
                data=[
                    go.Scatter(
                        x=soybean_df["日期"],
                        y=soybean_df["Close"],
                        mode="lines",
                        name="收盤價",
                    )
                ]
            )

        fig.update_layout(
            title="CBOT 大豆期貨歷史行情（ZS=F）",
            xaxis_title="日期",
            yaxis_title="美分／蒲式耳",
            height=560,
            xaxis_rangeslider_visible=False,
            hovermode="x unified",
            template="plotly_white",
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(
                family="Arial",
                size=13,
                color="#17365D"
            ),
            title_font=dict(
                size=20,
                color="#10243A"
            ),
            margin=dict(l=30, r=30, t=70, b=40),
            xaxis=dict(
                showgrid=True,
                gridcolor="#E8EEF5"
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor="#E8EEF5"
            )
        )
        st.plotly_chart(fig, width="stretch")

        with st.expander("查看資料與單位說明"):
            st.write(
                f"一口標準合約為 {CONTRACT_BUSHELS:,} 蒲式耳，約 {CONTRACT_METRIC_TONS:,.2f} 公噸。"
            )
            st.write("美元／公噸 = 美分／蒲式耳 ÷ 100 × 36.7437。")
            display_cols = [c for c in ["日期", "Open", "High", "Low", "Close", "Volume"] if c in soybean_df.columns]
            st.dataframe(soybean_df[display_cols].tail(20), width="stretch", hide_index=True)

        st.caption(
            f"資料更新時間：{datetime.now().strftime('%Y-%m-%d %H:%M')}｜"
            "ZS=F 為行情代理資料，後續回測仍須確認現貨資料、合約月份及換月方式。"
        )


# =====================================================
# 模組 2：大豆採購曝險管理
# =====================================================
elif menu == "2. 大豆採購曝險管理":
    st.markdown("""
<div style="background:linear-gradient(120deg,#10243A,#176B68);padding:28px 34px;border-radius:16px;margin-bottom:22px;">
<p style="color:#8FE3CF;font-size:13px;font-weight:600;">PROCUREMENT RISK MANAGEMENT</p>
<h2 style="color:white;font-size:30px;margin:8px 0;">📝 大豆採購曝險管理</h2>
<p style="color:#DCECE9;font-size:14px;">Soybean Procurement & Exposure Management</p>
</div>
""", unsafe_allow_html=True)

    st.caption("建立未來大豆採購需求，追蹤採購期限、避險比例與避險狀態。")
    show_database_status()

    if not SUPABASE_READY:
        st.warning("請先完成 Supabase 設定，並執行 soybean_exposures 建表 SQL。")
        st.stop()

    status_map = {
        "Unhedged": "尚未避險",
        "Partially Hedged": "部分避險",
        "Futures Hedged": "期貨避險",
        "Closed": "已結清",
        "Expired": "已到期",
    }
    reverse_status_map = {v: k for k, v in status_map.items()}

    st.subheader("新增大豆採購需求")
    with st.container(border=True):
        row1_col1, row1_col2, row1_col3 = st.columns(3)
        with row1_col1:
            purchase_order_no = st.text_input("採購單號", placeholder="例如：SOY-2026-001", key="keep_724")
        with row1_col2:
            quantity = st.number_input("採購數量", min_value=0.0, step=10.0, format="%.2f", key="keep_726")
        with row1_col3:
            quantity_unit = st.selectbox("數量單位", ["公噸", "蒲式耳"], key="keep_728")

        row2_col1, row2_col2, row2_col3 = st.columns(3)
        with row2_col1:
            expected_purchase_date = st.date_input("預計採購日", value=date.today(), key="keep_732")
        with row2_col2:
            futures_contract = st.text_input("預計期貨合約", placeholder="例如：ZSX26，可暫時留白", key="keep_734")
        with row2_col3:
            hedge_ratio_pct = st.number_input(
                "預計避險比例（%）", min_value=0.0, max_value=100.0, value=0.0, step=5.0
            , key="keep_736")

        submitted = st.button("💾 新增採購需求", type="primary")

        if submitted:
            if not purchase_order_no.strip():
                st.warning("請輸入採購單號。")
            elif quantity <= 0:
                st.warning("採購數量必須大於 0。")
            else:
                try:
                    payload = {
                        "user_id": 1,
                        "purchase_order_no": purchase_order_no.strip(),
                        "commodity": "Soybean",
                        "quantity": float(quantity),
                        "quantity_unit": quantity_unit,
                        "expected_purchase_date": str(expected_purchase_date),
                        "futures_contract": futures_contract.strip() or None,
                        "hedge_ratio": float(hedge_ratio_pct) / 100.0,
                        "status": "Unhedged" if hedge_ratio_pct == 0 else "Partially Hedged",
                    }
                    supabase.table("soybean_exposures").insert(payload).execute()
                    st.success(f"已新增採購需求：{purchase_order_no.strip()}")
                    st.session_state["clear_exposure_draft"] = True
                    st.rerun()
                except Exception as exc:
                    st.error(f"新增失敗：{exc}")
                    st.info("若訊息顯示找不到資料表，請先在 Supabase SQL Editor 執行建表 SQL。")

    st.divider()
    st.subheader("目前大豆採購曝險總表")

    try:
        response = (
            supabase.table("soybean_exposures")
            .select("*")
            .order("expected_purchase_date")
            .execute()
        )
        records = response.data or []

        if not records:
            st.info("目前尚無大豆採購需求。請先新增第一筆資料。")
        else:
            df_raw = pd.DataFrame(records)
            df_raw["expected_purchase_date"] = pd.to_datetime(
                df_raw["expected_purchase_date"], errors="coerce"
            )
            today_ts = pd.Timestamp(date.today())
            df_raw["days_to_purchase"] = (
                df_raw["expected_purchase_date"].dt.normalize() - today_ts
            ).dt.days

            def maturity_bucket(days):
                if pd.isna(days):
                    return "日期異常"
                if days < 0:
                    return "已逾期"
                if days <= 30:
                    return "短期（30天內）"
                if days <= 90:
                    return "中期（31～90天）"
                return "長期（91天以上）"

            df_raw["maturity_bucket"] = df_raw["days_to_purchase"].apply(maturity_bucket)
            df_raw["hedge_ratio"] = pd.to_numeric(df_raw.get("hedge_ratio", 0), errors="coerce").fillna(0)
            df_raw["quantity"] = pd.to_numeric(df_raw["quantity"], errors="coerce").fillna(0)
            df_raw["hedged_quantity"] = df_raw["quantity"] * df_raw["hedge_ratio"]
            df_raw["unhedged_quantity"] = df_raw["quantity"] - df_raw["hedged_quantity"]

            metric1, metric2, metric3, metric4 = st.columns(4)
            metric1.metric("採購需求筆數", f"{len(df_raw):,}")
            metric2.metric("公噸採購量", f"{df_raw.loc[df_raw['quantity_unit'] == '公噸', 'quantity'].sum():,.2f}")
            metric3.metric("平均避險比例", f"{df_raw['hedge_ratio'].mean():.1%}")
            metric4.metric("30天內需求", f"{((df_raw['days_to_purchase'] >= 0) & (df_raw['days_to_purchase'] <= 30)).sum():,}")

            df_display = df_raw.copy()
            df_display.insert(0, "序號", range(1, len(df_display) + 1))
            df_display["避險比例"] = df_display["hedge_ratio"].map(lambda x: f"{x:.1%}")
            df_display["狀態"] = df_display["status"].map(status_map).fillna(df_display["status"])
            df_display["預計採購日"] = df_display["expected_purchase_date"].dt.strftime("%Y-%m-%d")
            df_display = df_display.rename(columns={
                "purchase_order_no": "採購單號",
                "commodity": "商品",
                "quantity": "採購數量",
                "quantity_unit": "單位",
                "futures_contract": "期貨合約",
                "days_to_purchase": "剩餘天數",
                "maturity_bucket": "期限分類",
                "hedged_quantity": "已避險數量",
                "unhedged_quantity": "未避險數量",
            })
            visible_cols = [
                "序號", "採購單號", "商品", "採購數量", "單位", "預計採購日",
                "剩餘天數", "期限分類", "期貨合約", "避險比例", "已避險數量",
                "未避險數量", "狀態",
            ]
            for quantity_col in ["採購數量", "已避險數量", "未避險數量"]:
                df_display[quantity_col] = pd.to_numeric(
                    df_display[quantity_col], errors="coerce"
                ).round(2)
            st.dataframe(
                df_display[visible_cols],
                width="stretch",
                hide_index=True,
                column_config={
                    "採購數量": st.column_config.NumberColumn(format="%.2f"),
                    "已避險數量": st.column_config.NumberColumn(format="%.2f"),
                    "未避險數量": st.column_config.NumberColumn(format="%.2f"),
                },
            )

            st.divider()
            action_col1, action_col2 = st.columns(2)

            options = []
            option_to_id = {}
            for row in df_raw.itertuples():
                label = f"{row.purchase_order_no}｜{row.quantity:,.2f} {row.quantity_unit}｜{row.expected_purchase_date:%Y-%m-%d}"
                options.append(label)
                option_to_id[label] = row.exposure_id

            with action_col1:
                st.subheader("更新避險狀態")
                update_item = st.selectbox("選擇採購需求", options, key="update_soybean_item")
                update_selected_id = option_to_id[update_item]
                update_selected_row = df_raw.loc[
                    df_raw["exposure_id"] == update_selected_id
                ].iloc[0]
                current_status_cn = status_map.get(
                    update_selected_row["status"], "尚未避險"
                )
                status_options = list(reverse_status_map.keys())
                update_status_cn = st.selectbox(
                    "新狀態",
                    status_options,
                    index=status_options.index(current_status_cn),
                    key=f"update_status_{update_selected_id}",
                )
                update_ratio_pct = st.number_input(
                    "實際／目前避險比例（%）",
                    min_value=0.0,
                    max_value=100.0,
                    value=float(update_selected_row["hedge_ratio"] * 100),
                    step=0.1,
                    key=f"update_ratio_{update_selected_id}",
                )
                if st.button("更新狀態與比例", type="primary"):
                    try:
                        selected_id = update_selected_id
                        update_payload = {
                            "status": reverse_status_map[update_status_cn],
                            "hedge_ratio": float(update_ratio_pct) / 100.0,
                        }
                        (
                            supabase.table("soybean_exposures")
                            .update(update_payload)
                            .eq("exposure_id", selected_id)
                            .execute()
                        )
                        st.success("採購需求已更新。")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"更新失敗：{exc}")

            with action_col2:
                st.subheader("帶入試算與刪除")
                selected_item = st.selectbox("選擇資料", options, key="select_soybean_item")
                selected_id = option_to_id[selected_item]
                selected_row = df_raw.loc[df_raw["exposure_id"] == selected_id].iloc[0]

                if st.button("帶入期貨避險試算"):
                    for _key in ("keep_974", "keep_975", "keep_979", "keep_991"):
                        st.session_state.pop(_key, None)
                    st.session_state["selected_soybean_exposure"] = {
                        "exposure_id": int(selected_row["exposure_id"]),
                        "purchase_order_no": selected_row["purchase_order_no"],
                        "quantity": float(selected_row["quantity"]),
                        "quantity_unit": selected_row["quantity_unit"],
                        "expected_purchase_date": selected_row["expected_purchase_date"].strftime("%Y-%m-%d"),
                        "days_to_purchase": int(selected_row["days_to_purchase"]),
                        "futures_contract": selected_row.get("futures_contract") or "",
                        "hedge_ratio": float(selected_row["hedge_ratio"]),
                    }
                    st.success(f"已將 {selected_row['purchase_order_no']} 帶入模組3。")

                st.warning("刪除後無法復原。")
                if st.button("刪除此筆採購需求"):
                    try:
                        (
                            supabase.table("soybean_exposures")
                            .delete()
                            .eq("exposure_id", selected_id)
                            .execute()
                        )
                        st.success("資料已刪除。")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"刪除失敗：{exc}")

    except Exception as exc:
        st.error(f"讀取 soybean_exposures 時發生錯誤：{exc}")
        st.info("請確認已在 Supabase 建立 soybean_exposures，且 RLS Policy 允許目前金鑰存取。")


# =====================================================
# 模組 3：大豆期貨避險試算器
# =====================================================
elif menu == "3. 期貨避險試算器":
    st.markdown("""
<div style="background:linear-gradient(120deg,#10243A,#176B68);padding:28px 34px;border-radius:16px;margin-bottom:22px;">
<p style="color:#8FE3CF;font-size:13px;font-weight:600;">HEDGING STRATEGY CALCULATOR</p>
<h2 style="color:white;font-size:30px;margin:8px 0;">🧮 期貨避險試算器</h2>
<p style="color:#DCECE9;font-size:14px;">Soybean Futures Hedging Calculator</p>
</div>
""", unsafe_allow_html=True)
    st.caption("針對未來大豆採購需求，計算多頭期貨避險口數、實際覆蓋率與名目價值。")

    selected = st.session_state.get("selected_soybean_exposure")
    if selected:
        st.success(f"已載入採購單：{selected['purchase_order_no']}")

    try:
        latest_df = fetch_soybean_futures("1mo", "1d")
        market_price = float(latest_df.iloc[-1]["Close"]) if not latest_df.empty else 0.0
        market_date = latest_df.iloc[-1]["日期"].strftime("%Y-%m-%d") if not latest_df.empty else "無資料"
    except Exception:
        market_price = 0.0
        market_date = "無資料"

    default_quantity = float(selected["quantity"]) if selected else 500.0
    default_unit = selected["quantity_unit"] if selected else "公噸"
    default_ratio = float(selected["hedge_ratio"] * 100) if selected else 50.0
    default_contract = selected.get("futures_contract", "") if selected else ""

    with st.container(border=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            quantity = st.number_input("採購數量", min_value=0.01, value=default_quantity, step=10.0, key="keep_974")
            quantity_unit = st.selectbox(
                "數量單位", ["公噸", "蒲式耳"], index=0 if default_unit == "公噸" else 1
            , key="keep_975")
        with c2:
            hedge_ratio_pct = st.number_input(
                "目標避險比例（%）", min_value=0.0, max_value=100.0,
                value=default_ratio, step=5.0
            , key="keep_979")
            rounding_method = st.selectbox("期貨口數取整方式", ["四捨五入", "向下取整", "向上取整"], key="keep_983")
        with c3:
            futures_price = st.number_input(
                "期貨建倉價格（美分／蒲式耳）",
                min_value=0.01,
                value=market_price if market_price > 0 else 1000.0,
                step=1.0,
             key="keep_985")
            futures_contract = st.text_input("期貨合約代碼", value=default_contract, placeholder="例如：ZSX26", key="keep_991")

        commission_per_contract = st.number_input(
            "每口單邊交易成本（美元，可填0）", min_value=0.0, value=0.0, step=1.0
        , key="keep_993")
        calculated = st.button("開始計算", type="primary")

    if calculated:
        quantity_bushels = quantity * BUSHELS_PER_METRIC_TON if quantity_unit == "公噸" else quantity
        quantity_metric_tons = quantity if quantity_unit == "公噸" else quantity / BUSHELS_PER_METRIC_TON
        target_ratio = hedge_ratio_pct / 100.0
        target_bushels = quantity_bushels * target_ratio
        theoretical_contracts = target_bushels / CONTRACT_BUSHELS

        if rounding_method == "向下取整":
            actual_contracts = int(np.floor(theoretical_contracts))
        elif rounding_method == "向上取整":
            actual_contracts = int(np.ceil(theoretical_contracts))
        else:
            actual_contracts = int(np.floor(theoretical_contracts + 0.5))

        actual_hedged_bushels = actual_contracts * CONTRACT_BUSHELS
        actual_hedged_tons = actual_hedged_bushels / BUSHELS_PER_METRIC_TON
        actual_ratio = actual_hedged_bushels / quantity_bushels if quantity_bushels else 0.0
        unhedged_bushels = quantity_bushels - actual_hedged_bushels
        unhedged_tons = unhedged_bushels / BUSHELS_PER_METRIC_TON
        nominal_value = actual_hedged_bushels * futures_price / 100.0
        round_trip_cost = actual_contracts * commission_per_contract * 2

        st.divider()
        st.subheader("試算結果")
        r1, r2, r3, r4 = st.columns(4)
        r1.metric("理論期貨口數", f"{theoretical_contracts:.2f} 口")
        r2.metric("實際期貨口數", f"{actual_contracts} 口")
        r3.metric(
            "實際避險覆蓋率",
            f"{actual_ratio:.2%}",
            f"與目標相差 {actual_ratio - target_ratio:+.2%}",
            delta_color="off",
        )
        r4.metric("期貨部位名目價值", f"US$ {nominal_value:,.2f}")

        detail = pd.DataFrame({
            "項目": [
                "原始採購數量", "換算採購數量", "目標避險數量", "實際避險數量",
                "未避險數量", "每口合約規模", "建倉價格", "估計來回交易成本"
            ],
            "結果": [
                f"{quantity:,.2f} {quantity_unit}",
                f"{quantity_bushels:,.2f} 蒲式耳（{quantity_metric_tons:,.2f} 公噸）",
                f"{target_bushels:,.2f} 蒲式耳",
                f"{actual_hedged_bushels:,.2f} 蒲式耳（{actual_hedged_tons:,.2f} 公噸）",
                f"{unhedged_bushels:,.2f} 蒲式耳（{unhedged_tons:,.2f} 公噸）",
                f"{CONTRACT_BUSHELS:,} 蒲式耳（約 {CONTRACT_METRIC_TONS:,.2f} 公噸）",
                f"{futures_price:,.2f} 美分／蒲式耳",
                f"US$ {round_trip_cost:,.2f}",
            ]
        })
        st.dataframe(detail, width="stretch", hide_index=True)

        compare_rows = []
        for method in ["向下取整", "四捨五入", "向上取整"]:
            if method == "向下取整":
                contracts = int(np.floor(theoretical_contracts))
            elif method == "向上取整":
                contracts = int(np.ceil(theoretical_contracts))
            else:
                contracts = int(np.floor(theoretical_contracts + 0.5))
            covered = contracts * CONTRACT_BUSHELS
            ratio = covered / quantity_bushels if quantity_bushels else 0
            compare_rows.append({
                "取整方式": method,
                "期貨口數": contracts,
                "覆蓋蒲式耳": covered,
                "實際覆蓋率": f"{ratio:.2%}",
                "與目標差距": f"{ratio-target_ratio:+.2%}",
            })
        st.subheader("不同取整方式比較")
        st.dataframe(pd.DataFrame(compare_rows), width="stretch", hide_index=True)

        if actual_contracts == 0 and target_ratio > 0:
            st.warning("採購規模或避險比例不足一口標準期貨，取整後為0口。可考慮調整比例或研究微型合約。")
        elif actual_ratio > 1:
            st.warning("實際覆蓋率超過100%，屬於超額避險；價格反向變動時可能增加額外風險。")
        elif actual_ratio > target_ratio:
            st.info("實際口數略高於目標避險比例，存在部分超額覆蓋。")
        elif actual_ratio < target_ratio:
            st.info("實際口數低於目標避險比例，仍保留部分未避險曝險。")

        st.markdown(
            f"""
            ### 操作解讀
            大豆採購方擔心未來價格上漲，因此採用**多頭避險**：
            1. 現在買進 **{actual_contracts} 口**大豆期貨。
            2. 實際採購大豆時，在現貨市場買入大豆。
            3. 同時賣出期貨平倉，以期貨損益抵銷部分現貨成本變動。

            行情參考日期：**{market_date}**。期貨避險主要目的為降低採購成本波動，不保證產生獲利。
            """
        )

        st.session_state["soybean_hedge_result"] = {
            "exposure_id": selected.get("exposure_id") if selected else None,
            "purchase_order_no": selected.get("purchase_order_no") if selected else "手動試算",
            "quantity": float(quantity),
            "quantity_unit": quantity_unit,
            "target_hedge_ratio": float(target_ratio),
            "actual_hedge_ratio": float(actual_ratio),
            "futures_contract": futures_contract,
            "entry_futures_price": float(futures_price),
            "contracts_count": int(actual_contracts),
            "nominal_value_usd": float(nominal_value),
            "actual_hedged_bushels": float(actual_hedged_bushels),
            "actual_hedged_tons": float(actual_hedged_tons),
            "unhedged_bushels": float(unhedged_bushels),
            "unhedged_tons": float(unhedged_tons),
        }

        # -----------------------------------------------------
# 將已保存的試算結果寫回 Supabase
# 此區塊必須放在 if calculated 外面
# -----------------------------------------------------
saved_result = st.session_state.get("soybean_hedge_result")

if menu == "3. 期貨避險試算器" and saved_result:
    st.divider()
    st.subheader("💾 儲存避險試算結果")

    saved_order = saved_result.get(
        "purchase_order_no",
        "手動試算"
    )
    saved_contracts = saved_result.get(
        "contracts_count",
        0
    )
    saved_ratio = saved_result.get(
        "actual_hedge_ratio",
        0.0
    )

    st.info(
        f"目前待儲存結果：{saved_order}｜"
        f"{saved_contracts} 口期貨｜"
        f"實際覆蓋率 {saved_ratio:.2%}"
    )

    exposure_id = saved_result.get("exposure_id")

    if exposure_id is None:
        st.warning(
            "這是手動試算結果，沒有對應的採購需求，"
            "因此無法寫回資料庫。"
        )

    elif not SUPABASE_READY:
        st.warning(
            "目前未連線 Supabase，無法寫回資料庫。"
        )

    else:
        if st.button(
            "💾 將試算結果寫回採購需求",
            type="primary",
            key="save_soybean_hedge_result"
        ):
            try:
                actual_ratio = float(
                    saved_result["actual_hedge_ratio"]
                )
                contracts_count = int(
                    saved_result["contracts_count"]
                )

                if contracts_count <= 0:
                    new_status = "Unhedged"
                elif actual_ratio >= 0.999:
                    new_status = "Futures Hedged"
                else:
                    new_status = "Partially Hedged"

                update_payload = {
                    "hedge_ratio": min(
                        actual_ratio,
                        1.0
                    ),
                    "futures_contract": (
                        saved_result.get(
                            "futures_contract"
                        )
                        or None
                    ),
                    "entry_futures_price": float(
                        saved_result[
                            "entry_futures_price"
                        ]
                    ),
                    "contracts_count": contracts_count,
                    "status": new_status,
                }

                (
                    supabase.table(
                        "soybean_exposures"
                    )
                    .update(update_payload)
                    .eq(
                        "exposure_id",
                        exposure_id
                    )
                    .execute()
                )

                if (
                    "selected_soybean_exposure"
                    in st.session_state
                ):
                    st.session_state[
                        "selected_soybean_exposure"
                    ]["hedge_ratio"] = min(
                        actual_ratio,
                        1.0
                    )

                st.success(
                    "✅ 試算結果已成功寫回 "
                    "soybean_exposures。"
                )

                st.info(
                    "請回到「2. 大豆採購曝險管理」"
                    "查看更新後的比例、數量與狀態。"
                )

            except Exception as exc:
                st.error(
                    f"❌ 試算結果寫回失敗：{exc}"
                )


# =====================================================
# 模組 4～5：下一階段逐一改造
# =====================================================
elif menu == "4. 情境分析":
    st.markdown("""
<div style="background:linear-gradient(120deg,#10243A,#176B68);padding:28px 34px;border-radius:16px;margin-bottom:22px;">
<p style="color:#8FE3CF;font-size:13px;font-weight:600;">RISK SCENARIO ANALYSIS</p>
<h2 style="color:white;font-size:30px;margin:8px 0;">📊 情境分析</h2>
<p style="color:#DCECE9;font-size:14px;">Soybean Price Risk & Hedging Scenario Analysis</p>
</div>
""", unsafe_allow_html=True)
    st.caption(
        "模擬未來大豆現貨與期貨價格變動，"
        "比較不避險及不同期貨避險比例下的有效採購成本。"
    )

    saved_result = st.session_state.get(
        "soybean_hedge_result"
    )
    selected_exposure = st.session_state.get(
        "selected_soybean_exposure"
    )

    # -------------------------------------------------
    # 預設值
    # -------------------------------------------------
    if saved_result:
        default_quantity = float(
            saved_result.get("quantity", 500.0)
        )
        default_unit = saved_result.get(
            "quantity_unit",
            "公噸"
        )
        default_entry_futures_price = float(
            saved_result.get(
                "entry_futures_price",
                1200.0
            )
        )
        default_contracts = int(
            saved_result.get(
                "contracts_count",
                0
            )
        )
        loaded_order_no = saved_result.get(
            "purchase_order_no",
            "手動試算"
        )

        st.success(
            f"已載入模組3結果：{loaded_order_no}｜"
            f"{default_contracts}口期貨"
        )

    elif selected_exposure:
        default_quantity = float(
            selected_exposure.get(
                "quantity",
                500.0
            )
        )
        default_unit = selected_exposure.get(
            "quantity_unit",
            "公噸"
        )
        default_entry_futures_price = 1200.0
        default_contracts = 0

        st.info(
            "目前已載入模組2的採購資料，"
            "但尚未取得模組3完整試算結果。"
        )

    else:
        default_quantity = 500.0
        default_unit = "公噸"
        default_entry_futures_price = 1200.0
        default_contracts = 2

        st.info(
            "目前沒有模組2或模組3的資料，"
            "可以使用下方欄位進行手動情境分析。"
        )

    # -------------------------------------------------
    # 情境分析輸入
    # -------------------------------------------------
    with st.container(border=True):
        col1, col2, col3 = st.columns(3)

        with col1:
            scenario_quantity = st.number_input(
                "採購數量",
                min_value=0.01,
                value=default_quantity,
                step=10.0
            , key="keep_1324")

            scenario_unit = st.selectbox(
                "數量單位",
                ["公噸", "蒲式耳"],
                index=(
                    0
                    if default_unit == "公噸"
                    else 1
                )
            , key="keep_1331")

        with col2:
            entry_spot_price = st.number_input(
                "目前現貨價格（美分／蒲式耳）",
                min_value=0.01,
                value=default_entry_futures_price,
                step=1.0
            , key="keep_1342")

            entry_futures_price = st.number_input(
                "期貨建倉價格（美分／蒲式耳）",
                min_value=0.01,
                value=default_entry_futures_price,
                step=1.0
            , key="keep_1349")

        with col3:
            selected_contracts = st.number_input(
                "實際期貨口數",
                min_value=0,
                value=default_contracts,
                step=1
            , key="keep_1357")

            transaction_cost = st.number_input(
                "每口來回交易成本（美元）",
                min_value=0.0,
                value=0.0,
                step=1.0
            , key="keep_1364")

        st.markdown("#### 基差假設")

        basis_col1, basis_col2 = st.columns(2)

        with basis_col1:
            entry_basis = st.number_input(
                "建倉時基差（現貨－期貨）",
                value=(
                    entry_spot_price
                    - entry_futures_price
                ),
                step=1.0
            , key="keep_1376")

        with basis_col2:
            ending_basis = st.number_input(
                "採購時基差（現貨－期貨）",
                value=(
                    entry_spot_price
                    - entry_futures_price
                ),
                step=1.0
            , key="keep_1386")

        scenario_changes_text = st.text_input(
            "價格變動情境（%，以逗號分隔）",
            value="-20,-10,0,10,20"
        , key="keep_1395")

        practical = practical_inputs("scenario_")
        holding_months = st.number_input("預計持有月數",min_value=1,value=3,step=1, key="keep_1401")
        run_scenario = st.button(
            "開始情境分析",
            type="primary", disabled=bool(practical_issue(practical))
        )

    # -------------------------------------------------
    # 執行情境分析
    # -------------------------------------------------
    if run_scenario:
        try:
            scenario_changes = [
                float(value.strip()) / 100
                for value in scenario_changes_text.split(",")
                if value.strip()
            ]

            if not scenario_changes:
                raise ValueError(
                    "請至少輸入一個價格變動情境。"
                )

            if scenario_unit == "公噸":
                total_bushels = (
                    scenario_quantity
                    * BUSHELS_PER_METRIC_TON
                )
            else:
                total_bushels = scenario_quantity

            actual_contracts = int(
                selected_contracts
            )

            hedged_bushels = (
                actual_contracts
                * CONTRACT_BUSHELS
            )

            actual_hedge_ratio = (
                hedged_bushels / total_bushels
                if total_bushels > 0
                else 0
            )

            if practical_issue(practical):
                raise ValueError(practical_issue(practical))
            slip_cost, roll_cost, funding_cost = practical_cost(practical, holding_months)
            total_transaction_cost = actual_contracts*(transaction_cost+slip_cost+roll_cost+funding_cost)
            st.caption(f"初始保證金 US$ {actual_contracts*practical['initial']:,.2f}；維持保證金 US$ {actual_contracts*practical['maintenance']:,.2f}。保證金本金不列入採購成本。")

            results = []

            for price_change in scenario_changes:
                # 未來現貨價格
                future_spot_price = (
                    entry_spot_price
                    * (1 + price_change)
                )

                # 依照期末基差推算期貨平倉價格
                future_futures_price = (
                    future_spot_price
                    - ending_basis
                )

                # 未避險的現貨採購成本
                unhedged_cash_cost = (
                    total_bushels
                    * (future_spot_price + practical["region"] + practical["quality"])
                    / 100
                )

                # 多頭期貨損益
                futures_profit_loss = (
                    hedged_bushels
                    * (
                        future_futures_price
                        - entry_futures_price
                    )
                    / 100
                )

                # 避險後有效採購成本
                hedged_effective_cost = (
                    unhedged_cash_cost
                    - futures_profit_loss
                    + total_transaction_cost
                )

                # 每蒲式耳有效採購價格
                effective_price_per_bushel = (
                    hedged_effective_cost
                    / total_bushels
                    if total_bushels > 0
                    else 0
                )

                # 避險相對不避險的成本差異
                cost_difference = (
                    hedged_effective_cost
                    - unhedged_cash_cost
                )

                results.append({
                    "價格變動率": price_change,
                    "未來現貨價格": future_spot_price + practical["region"] + practical["quality"],
                    "期貨平倉價格": future_futures_price,
                    "不避險採購成本": unhedged_cash_cost,
                    "期貨損益": futures_profit_loss,
                    "交易成本": total_transaction_cost,
                    "避險後有效成本": hedged_effective_cost,
                    "每蒲式耳有效價格（美元）":
                        effective_price_per_bushel,
                    "相對成本變化": cost_difference
                })

            scenario_df = pd.DataFrame(results)

            st.divider()
            st.subheader("情境分析結果")

            metric1, metric2, metric3, metric4 = (
                st.columns(4)
            )

            metric1.metric(
                "總採購量",
                f"{total_bushels:,.2f} 蒲式耳"
            )

            metric2.metric(
                "期貨口數",
                f"{actual_contracts} 口"
            )

            metric3.metric(
                "實際避險覆蓋率",
                f"{actual_hedge_ratio:.2%}"
            )

            metric4.metric(
                "基差變動",
                f"{ending_basis - entry_basis:+.2f}"
            )

            # -----------------------------------------
            # 顯示結果表格
            # -----------------------------------------
            display_df = scenario_df.copy()

            display_df["價格變動率"] = (
                display_df["價格變動率"]
                .map(lambda value: f"{value:+.0%}")
            )

            money_columns = [
                "不避險採購成本",
                "期貨損益",
                "交易成本",
                "避險後有效成本",
                "相對成本變化"
            ]

            for column in money_columns:
                display_df[column] = (
                    display_df[column]
                    .map(
                        lambda value:
                        f"US$ {value:,.2f}"
                    )
                )

            price_columns = [
                "未來現貨價格",
                "期貨平倉價格",
                "每蒲式耳有效價格（美元）"
            ]

            for column in price_columns:
                display_df[column] = (
                    display_df[column]
                    .map(
                        lambda value:
                        f"{value:,.2f}"
                    )
                )

            st.dataframe(
                display_df,
                width="stretch",
                hide_index=True
            )
            st.caption(
                "相對成本變化 = 避險後有效成本－不避險採購成本；"
                "負值代表避險後成本較低，正值代表避險後成本較高。"
            )

            # -----------------------------------------
            # 成本比較圖
            # -----------------------------------------
            cost_fig = go.Figure()

            cost_fig.add_trace(
                go.Scatter(
                    x=(
                        scenario_df["價格變動率"]
                        * 100
                    ),
                    y=scenario_df[
                        "不避險採購成本"
                    ],
                    mode="lines+markers",
                    name="不避險採購成本"
                )
            )

            cost_fig.add_trace(
                go.Scatter(
                    x=(
                        scenario_df["價格變動率"]
                        * 100
                    ),
                    y=scenario_df[
                        "避險後有效成本"
                    ],
                    mode="lines+markers",
                    name="期貨避險後有效成本"
                )
            )

            cost_fig.update_layout(
                title="不同價格情境下的採購成本比較",
                xaxis_title="大豆現貨價格變動率（%）",
                yaxis_title="採購成本（美元）",
                height=520,
                hovermode="x unified"
            )

            st.plotly_chart(
                cost_fig,
                width="stretch"
            )

            # -----------------------------------------
            # 期貨損益圖
            # -----------------------------------------
            pnl_colors = [
                (
                    "#2E8B57"
                    if value >= 0
                    else "#C0392B"
                )
                for value in scenario_df["期貨損益"]
            ]

            pnl_fig = go.Figure(
                data=[
                    go.Bar(
                        x=(
                            scenario_df[
                                "價格變動率"
                            ]
                            * 100
                        ),
                        y=scenario_df[
                            "期貨損益"
                        ],
                        marker_color=pnl_colors,
                        name="期貨損益"
                    )
                ]
            )

            # 零損益的柱狀圖高度為零，額外顯示零值標記與說明。
            zero_pnl = scenario_df["期貨損益"].abs() < 1e-9
            if zero_pnl.any():
                pnl_fig.add_trace(go.Scatter(
                    x=scenario_df.loc[zero_pnl, "價格變動率"] * 100,
                    y=scenario_df.loc[zero_pnl, "期貨損益"],
                    mode="markers+text",
                    text=["0"] * int(zero_pnl.sum()),
                    textposition="top center",
                    marker=dict(color="#087F87", size=9),
                    name="零損益",
                    hovertemplate="價格變動 %{x:.1f}%<br>期貨損益 0 美元<extra></extra>"
                ))
            if zero_pnl.all():
                pnl_fig.update_yaxes(range=[-1, 1])
                if actual_contracts == 0:
                    st.info("目前實際期貨口數為 0 口，各價格情境的期貨損益均為 0 美元。若要比較避險損益，請將期貨口數設為 1 口以上，再執行情境分析。")
                else:
                    st.info("目前設定下，各價格情境的期貨損益均為 0 美元。請確認建倉價格、採購時基差與價格變動情境。")

            pnl_fig.update_layout(
                title="不同價格情境下的期貨損益",
                xaxis_title="大豆現貨價格變動率（%）",
                yaxis_title="期貨損益（美元）",
                height=460
            )

            st.plotly_chart(
                pnl_fig,
                width="stretch"
            )

            # -----------------------------------------
            # 結果解讀
            # -----------------------------------------
            st.subheader("情境解讀")

            increase_results = scenario_df[
                scenario_df["價格變動率"] > 0
            ]

            decrease_results = scenario_df[
                scenario_df["價格變動率"] < 0
            ]

            if not increase_results.empty:
                average_positive_futures_pnl = (
                    increase_results[
                        "期貨損益"
                    ].mean()
                )

                st.success(
                    "當大豆價格上漲時，多頭期貨部位"
                    f"平均產生 US$ "
                    f"{average_positive_futures_pnl:,.2f} "
                    "的期貨損益，可抵銷部分現貨"
                    "採購成本增加。"
                )

            if not decrease_results.empty:
                average_negative_futures_pnl = (
                    decrease_results[
                        "期貨損益"
                    ].mean()
                )

                st.info(
                    "當大豆價格下跌時，現貨採購成本"
                    "下降，但多頭期貨部位可能產生"
                    f"損失；目前下跌情境的平均期貨"
                    f"損益為 US$ "
                    f"{average_negative_futures_pnl:,.2f}。"
                )

            if ending_basis != entry_basis:
                st.warning(
                    "建倉與採購時的基差不同，"
                    "因此現貨價格與期貨價格不會"
                    "完全同步變動，仍存在基差風險。"
                )
            else:
                st.info(
                    "目前假設建倉與採購時基差相同。"
                    "在這項簡化假設下，期貨避險效果"
                    "主要受避險比例與整數口數影響。"
                )

            st.markdown(
                """
                ### 計算邏輯

                ```text
                不避險採購成本
                = 未來現貨價格 × 採購數量

                多頭期貨損益
                =（期貨平倉價格－期貨建倉價格）
                  × 實際避險數量

                避險後有效成本
                = 現貨採購成本
                  －期貨損益
                  ＋交易成本
                ```

                期貨避險的目的不是保證成本最低，
                而是降低大豆採購成本受市場價格變動
                影響的程度。
                """
            )

            st.session_state[
                "soybean_scenario_result"
            ] = scenario_df
            st.session_state["scenario_practical_snapshot"] = dict(practical)
            st.success("實務交易參數已暫存，可至 5. 歷史回測一鍵帶入。")

        except ValueError as exc:
            st.error(f"情境設定錯誤：{exc}", icon="❗")

        except Exception as exc:
            st.error(f"情境分析失敗：{exc}")

    if not run_scenario and "soybean_scenario_result" in st.session_state:
        st.subheader("上次情境分析結果")
        st.caption("以下為上次成功計算的結果；修改參數後請重新執行。")
        st.dataframe(st.session_state["soybean_scenario_result"], width="stretch")

    st.warning(
        "本情境分析已納入設定的滑價、換月成本、保證金資金成本及現貨升貼水；"
        "每日結算另於歷史回測獨立模擬。各項參數為使用者假設，非實際成交紀錄。"
    )

elif menu == "5. 歷史回測":
    st.markdown("""
<div style="background:linear-gradient(120deg,#10243A,#176B68);padding:28px 34px;border-radius:16px;margin-bottom:22px;">
<p style="color:#8FE3CF;font-size:13px;font-weight:600;">USDA BASIS BACKTEST</p>
<h2 style="color:white;font-size:30px;line-height:1.35;margin:8px 0;">⏳ USDA 現貨與 CBOT 期貨：真實基差歷史回測</h2>
<p style="color:#DCECE9;font-size:14px;">USDA Spot Prices &amp; CBOT Soybean Futures | Historical Basis Backtest</p>
</div>
""", unsafe_allow_html=True)
    st.caption("USDA ERS 年鑑＋NASS 月度補充農民收取價格 × Yahoo Finance ZS=F 連續期貨代理行情")
    st.info("USDA NASS 為月度平均生產者收取價格，不是某一天、某交貨點的可成交現貨報價；"
            "本回測將同月期貨每日收盤價取月均值進行配對，以避免把月均價當作每日即時價。")
    saved = st.session_state.get("soybean_hedge_result") or st.session_state.get("selected_soybean_exposure") or {}
    # Copy only the last successfully submitted scenario, never the database.
    scenario_snapshot = st.session_state.get("scenario_practical_snapshot")
    def import_scenario_practical():
        snapshot = st.session_state.get("scenario_practical_snapshot")
        if snapshot is not None:
            st.session_state["backtest_practical_snapshot"] = dict(snapshot)
            for name, value in snapshot.items():
                st.session_state["backtest_" + name] = value
            st.session_state["backtest_import_notice"] = True

    for name, value in st.session_state.get("backtest_practical_snapshot", {}).items():
        st.session_state.setdefault("backtest_" + name, value)
    st.button("一鍵帶入情境分析參數", key="import_scenario_practical_button",
              on_click=import_scenario_practical, disabled=scenario_snapshot is None)
    if scenario_snapshot is None:
        st.caption("請先至 4. 情境分析成功執行一次，再回到此處帶入九項參數。")
    elif st.session_state.pop("backtest_import_notice", False):
        st.success("已帶入最近一次情境分析的九項實務參數，可修改後再執行回測。")
    st.caption("帶入會覆蓋九項實務參數，不會自動執行回測或修改資料庫。")
    with st.container(border=True):
        a,b,c = st.columns(3)
        with a:
            st.caption("現貨來源：USDA ERS 年鑑＋NASS 月度補充（免 API Key）")
            history_years = st.selectbox("回測期間", [1,2,3,5,10], index=3, key="keep_1833")
        with b:
            horizon = st.selectbox("提前避險月數", [1,2,3,6], index=2, key="keep_1835")
            quantity = st.number_input("每次採購數量", min_value=0.01,
                                       value=float(saved.get("quantity",500.0)), step=10.0, key="keep_1836")
            unit = st.selectbox("數量單位", ["公噸","蒲式耳"],
                                index=0 if saved.get("quantity_unit","公噸")=="公噸" else 1, key="keep_1838")
        with c:
            ratio_text = st.text_input("比較避險比例（%）", "0,50,80,100", key="keep_1841")
            transaction_cost = st.number_input("每口來回交易成本（美元）", min_value=0.0, value=0.0, key="keep_1842")
            frequency = st.selectbox("採購頻率", ["每月一次", "每季一次"], key="keep_1843")
        practical = practical_inputs("backtest_")
        run = st.button("取得 USDA 價格並執行基差回測", type="primary", disabled=bool(practical_issue(practical)))
    if run:
        st.session_state["backtest_practical_snapshot"] = dict(practical)
        try:
            if practical_issue(practical):
                raise ValueError(practical_issue(practical))
            slip_cost, roll_cost, funding_cost = practical_cost(practical,horizon)
            all_cost = transaction_cost+slip_cost+roll_cost+funding_cost
            ratios = sorted({float(x.strip())/100 for x in ratio_text.split(",") if x.strip()})
            if not ratios or any(not math.isfinite(x) or x<0 or x>1 for x in ratios):
                raise ValueError("避險比例須為 0 至 100 之間的數字。")
            with st.spinner("正在下載 USDA 月均現貨及 CBOT 期貨行情..."):
                spot = fetch_usda_spot(date.today().year-history_years-2)
                fut = fetch_soybean_futures("max", "1d")
            if fut.empty:
                raise ValueError("無法取得 Yahoo Finance ZS=F 期貨行情。")
            fut = fut[["日期","Close"]].copy()
            fut["日期"] = pd.to_datetime(fut["日期"], utc=True).dt.tz_localize(None)
            fut["月份"] = fut["日期"].dt.to_period("M")
            fut = fut.groupby("月份", as_index=False)["Close"].mean().rename(columns={"Close":"期貨價格"})
            spot["月份"] = spot["日期"].dt.to_period("M")
            prices = spot.merge(fut, on="月份", how="inner").sort_values("月份")
            prices = prices[prices["月份"] < pd.Timestamp.today().to_period("M")]
            if prices.empty:
                raise ValueError("沒有已完成月份的配對資料。")
            cutoff = prices["月份"].max() - history_years*12 + 1
            prices = prices[prices["月份"]>=cutoff].copy().reset_index(drop=True)
            prices["USDA原始現貨"] = prices["現貨價格"]
            prices["現貨價格"] += practical["region"] + practical["quality"]
            prices["基差"] = prices["現貨價格"] - prices["期貨價格"]
            if len(prices) < horizon+3:
                raise ValueError("現貨與期貨可配對月份不足，請延長回測期間或縮短避險月數。")
            qty = quantity * BUSHELS_PER_METRIC_TON if unit=="公噸" else quantity
            price_by_month = prices.set_index("月份")
            rows=[]
            months = prices["月份"].tolist()[::1 if frequency=="每月一次" else 3]
            for month in months:
                entry_month = month-horizon
                if entry_month not in price_by_month.index:
                    continue
                e=price_by_month.loc[entry_month]; x=price_by_month.loc[month]
                for ratio in ratios:
                    contracts=int(np.floor(qty*ratio/CONTRACT_BUSHELS+0.5))
                    pnl=contracts*CONTRACT_BUSHELS*(x["期貨價格"]-e["期貨價格"])/100
                    cash=qty*x["現貨價格"]/100
                    effective=cash-pnl+contracts*all_cost
                    rows.append({"採購月份":str(month),"建倉月份":str(entry_month),
                                 "目標避險比例":ratio,"實際避險比例":contracts*CONTRACT_BUSHELS/qty,
                                 "期貨口數":contracts,"建倉現貨":e["現貨價格"],"採購現貨":x["現貨價格"],
                                 "建倉期貨":e["期貨價格"],"平倉期貨":x["期貨價格"],
                                 "建倉基差":e["基差"],"採購基差":x["基差"],
                                 "基差變動":x["基差"]-e["基差"],
                                 "不避險採購成本":cash,"期貨損益":pnl,
                                 "交易成本":contracts*transaction_cost,"滑價成本":contracts*slip_cost,"換月調整成本":contracts*roll_cost,"保證金資金成本":contracts*funding_cost,"初始保證金":contracts*practical["initial"],"維持保證金":contracts*practical["maintenance"],"避險後有效成本":effective})
            detail=pd.DataFrame(rows)
            if detail.empty:
                raise ValueError("沒有可配對的建倉與採購月份。")
            if detail["採購月份"].nunique() < 2:
                raise ValueError("有效採購月份不足兩個，無法估算成本波動。")
            baseline=detail.drop_duplicates("採購月份")["不避險採購成本"].var(ddof=1)
            summary=[]
            for ratio,g in detail.groupby("目標避險比例"):
                var=g["避險後有效成本"].var(ddof=1)
                summary.append({"目標避險比例":ratio,"平均實際避險比例":g["實際避險比例"].mean(),
                                "平均期貨口數":g["期貨口數"].mean(),
                                "平均有效採購成本":g["避險後有效成本"].mean(),
                                "成本標準差":g["避險後有效成本"].std(ddof=1),
                                "平均基差變動":g["基差變動"].mean(),
                                "避險有效性":1-var/baseline if pd.notna(baseline) and baseline>0 else float("nan"),
                                "樣本數":len(g)})
            summary=pd.DataFrame(summary)
            status=spot.attrs.get('usda_status',{})
            if status.get('ok'):
                st.success(f"USDA 官方月報已檢查｜最新現貨月份：{spot['日期'].max():%Y-%m}｜檢查時間（伺服器）：{status['checked']}")
                st.markdown(f"[查看本次 USDA 官方月報]({status['source']})")
            else:
                st.warning(f"USDA 月報自動更新未成功，使用本地備援資料（截至 {spot['日期'].max():%Y-%m}）。請稍後重試。")
            st.success(f"成功取得 {len(spot)} 筆 USDA 原始月度價格；其中 {len(prices)} 個月可與期貨配對。")
            m1,m2,m3,m4=st.columns(4)
            m1.metric("有效採購月份", detail["採購月份"].nunique())
            m2.metric("最新配對基差",f'{prices.iloc[-1]["基差"]:+.2f} ¢/bu')
            m3.metric("平均基差",f'{prices["基差"].mean():+.2f} ¢/bu')
            best=summary.loc[summary["成本標準差"].idxmin()]
            m4.metric("成本最穩定策略",f'{best["目標避險比例"]:.0%}')
            st.subheader("USDA 現貨與 CBOT 期貨月均價格")
            chart=go.Figure()
            for col in ["現貨價格","期貨價格"]:
                chart.add_trace(go.Scatter(x=prices["日期"],y=prices[col],mode="lines+markers",name=col))
            chart.update_layout(yaxis_title="美分／蒲式耳",height=430,hovermode="x unified")
            st.plotly_chart(chart,width="stretch")
            st.subheader("歷史基差走勢（現貨－期貨）")
            basisfig=go.Figure(go.Scatter(x=prices["日期"],y=prices["基差"],mode="lines+markers",name="基差"))
            basisfig.add_hline(y=0,line_dash="dash")
            basisfig.update_layout(yaxis_title="美分／蒲式耳",height=420)
            st.plotly_chart(basisfig,width="stretch")
            st.subheader("避險策略回測摘要")
            st.dataframe(summary,width="stretch",hide_index=True)
            st.subheader("最佳避險比例自動推薦")
            # 同一組採購月份、價格及交易成本；搜尋 101 個目標比例。
            base = detail.drop_duplicates("採購月份").copy()
            candidates = []
            for pct in range(101):
                n = int(np.floor(qty * (pct / 100) / CONTRACT_BUSHELS + 0.5))
                actual = n * CONTRACT_BUSHELS / qty
                costs = (base["不避險採購成本"]
                         - n * CONTRACT_BUSHELS * (base["平倉期貨"] - base["建倉期貨"]) / 100
                         + n * all_cost)
                variance = costs.var(ddof=1)
                candidates.append({"目標比例（%）": pct, "期貨口數": n,
                                   "實際覆蓋率": actual, "平均成本": costs.mean(),
                                   "成本標準差": costs.std(ddof=1),
                                   "避險有效性": 1-variance/baseline if baseline>0 else np.nan})
            search = pd.DataFrame(candidates)
            # 預設不推薦超額避險；仍顯示所有候選結果。
            eligible = search[search["實際覆蓋率"] <= 1 + 1e-12]
            winner = eligible.sort_values(["成本標準差", "期貨口數"]).iloc[0]
            nbest = int(winner["期貨口數"])
            equivalent = search[search["期貨口數"] == nbest]
            lo, hi = int(equivalent["目標比例（%）"].min()), int(equivalent["目標比例（%）"].max())
            st.success(f"歷史樣本內推薦：{nbest} 口，實際覆蓋率 {winner['實際覆蓋率']:.2%}；"
                       f"目標比例 {lo}%～{hi}% 均對應相同口數。")
            k1,k2,k3 = st.columns(3)
            k1.metric("推薦期貨口數", f"{nbest} 口")
            k2.metric("實際避險比例", f"{winner['實際覆蓋率']:.2%}")
            k3.metric("歷史避險有效性", f"{winner['避險有效性']:.2%}")
            st.caption("搜尋 0～100%（每 1% 一格），四捨五入為整數口數；預設排除實際覆蓋率超過 100% 的推薦。相同口數具有相同成本。此為樣本內最佳化，並非未來績效保證。")
            if (search["實際覆蓋率"] > 1).any():
                st.warning("部分目標比例取整後會超額避險，已排除於推薦之外，但仍保留於搜尋圖表。")
            optfig = go.Figure(go.Scatter(x=search["目標比例（%）"], y=search["成本標準差"], mode="lines", line_shape="hv", name="成本標準差"))
            optfig.add_vrect(x0=lo, x1=hi, fillcolor="green", opacity=0.12, line_width=0)
            optfig.update_layout(xaxis_title="目標避險比例（%）", yaxis_title="成本標準差（美元）", height=420)
            st.plotly_chart(optfig, width="stretch")
            with st.expander("查看全部 101 種目標比例"):
                st.dataframe(search, width="stretch", hide_index=True, column_config={"實際覆蓋率":st.column_config.NumberColumn(format="percent"), "避險有效性":st.column_config.NumberColumn(format="percent")})
            st.subheader("各策略有效採購成本")
            costfig=go.Figure()
            for ratio,g in detail.groupby("目標避險比例"):
                costfig.add_trace(go.Scatter(x=g["採購月份"],y=g["避險後有效成本"],
                                             mode="lines+markers",name=f"{ratio:.0%}"))
            costfig.update_layout(yaxis_title="美元",height=480,hovermode="x unified")
            st.plotly_chart(costfig,width="stretch")
            with st.expander("查看 USDA 與期貨配對資料"):
                st.dataframe(prices,width="stretch",hide_index=True)
            with st.expander("查看逐筆回測與基差變動"):
                st.dataframe(detail,width="stretch",hide_index=True)
            st.download_button("下載回測明細 CSV",detail.to_csv(index=False).encode("utf-8-sig"),
                               file_name="usda_basis_backtest.csv",mime="text/csv")
            st.session_state["soybean_backtest_result"]={"summary":summary,"detail":detail,"prices":prices,"winner":winner,"search":search,"quantity":quantity,"unit":unit,"horizon":horizon,"frequency":frequency,"transaction_cost":transaction_cost,"practical":practical}
        except (ValueError, requests.RequestException) as exc:
            st.error(f"無法完成 USDA 基差回測：{exc}", icon="❗")
        except Exception as exc:
            st.error(f"歷史回測失敗：{exc}")
    if not run and "soybean_backtest_result" in st.session_state:
        _previous = st.session_state["soybean_backtest_result"]
        st.subheader("上次歷史回測結果")
        st.caption("以下為上次成功回測的摘要；修改參數後請重新執行。")
        st.dataframe(_previous["summary"], width="stretch", hide_index=True)
        st.metric("上次推薦期貨口數", f"{int(_previous['winner']['期貨口數'])} 口")
        st.download_button("下載上次回測明細 CSV", _previous["detail"].to_csv(index=False).encode("utf-8-sig"), file_name="usda_basis_backtest.csv", mime="text/csv")
    _cost_result = st.session_state.get("soybean_backtest_result")
    if _cost_result and _cost_result.get("practical"):
        st.subheader("實務交易成本明細")
        st.caption("依最近一次成功回測的設定計算，每次採購的額外成本；不是整段歷史累計。")
        _options = _cost_result['summary']['目標避險比例'].tolist()
        _ratio = st.selectbox("選擇成本明細策略", _options, format_func=lambda x:f"{x:.0%}", key="keep_cost_ratio")
        _n = int(_cost_result['summary'].loc[_cost_result['summary']['目標避險比例']==_ratio,'平均期貨口數'].iloc[0])
        _p = _cost_result['practical']
        _a,_b = st.columns(2)
        _a.metric("初始保證金需求", f"US$ {_n*_p['initial']:,.2f}")
        _b.metric("維持保證金需求", f"US$ {_n*_p['maintenance']:,.2f}")
        _costs = pd.DataFrame(cost_breakdown(_cost_result,_n),columns=["成本項目","金額（美元）"])
        st.dataframe(_costs,hide_index=True,width="stretch",column_config={"金額（美元）":st.column_config.NumberColumn(format="%.2f")})
        st.metric("額外成本合計",f"US$ {_costs['金額（美元）'].sum():,.2f}")
        # 直式長條圖：成本項目置於水平 X 軸，金額顯示在柱體上方。
        # 保留負成本與零成本，並避免長中文名稱直排、擠在一起。
        _cost_fig = go.Figure()
        _cost_fig.add_trace(go.Bar(
            x=_costs["成本項目"],
            y=_costs["金額（美元）"],
            marker_color=["#087F8C" if v >= 0 else "#D97706" for v in _costs["金額（美元）"]],
            text=[f"{v:,.2f}" for v in _costs["金額（美元）"]],
            textposition="outside",
            cliponaxis=False,
            hovertemplate="%{x}<br>US$ %{y:,.2f}<extra></extra>",
        ))
        _cost_fig.update_layout(
            title="每次採購的實務交易成本（美元）",
            template="plotly_white",
            height=500,
            margin=dict(l=50, r=25, t=75, b=145),
            xaxis=dict(title=None, tickangle=0, tickfont=dict(size=11), automargin=True),
            yaxis=dict(title="金額（美元）", zeroline=True, zerolinecolor="#9CA3AF"),
            showlegend=False,
            bargap=0.35,
        )
        # 長項目名稱改為水平分行，仍保留完整名稱供滑鼠懸停閱讀。
        _cost_fig.update_xaxes(tickmode="array",
            tickvals=_costs["成本項目"].tolist(),
            ticktext=[name.replace("（", "<br>（") if "（" in name else
                      (name[:4] + "<br>" + name[4:] if len(name) > 6 else name)
                      for name in _costs["成本項目"]])
        st.plotly_chart(_cost_fig, width="stretch")
        st.caption("地區及品質價差已包含於現貨採購成本，不可再次加計；保證金本金不列入成本。負值代表折價或成本減少。")
    st.subheader("每日結算與追加保證金模擬")
    st.caption("獨立資金壓力測試：上傳單一到期合約的每日正式結算價 CSV（date,settlement；美分／蒲式耳），第一筆為建倉基準。不可混用不同合約。未上傳時可使用 Yahoo 日收盤代理，並非正式結算價。")
    daily_file=st.file_uploader("每日結算 CSV",type=["csv"],key="daily_settlement")
    with st.container(border=True):
        d1,d2,d3=st.columns(3)
        dn=d1.number_input("每日結算口數",min_value=0,value=1,step=1, key="keep_2002")
        di=d2.number_input("每日結算初始保證金／口",min_value=1.0,value=3000.0, key="keep_2003")
        dm=d3.number_input("每日結算維持保證金／口",min_value=0.0,value=2500.0, key="keep_2004")
        daily_run=st.button("執行每日結算")
    if daily_run:
        try:
            if daily_file is not None:
                raw=pd.read_csv(daily_file); raw=raw[["date","settlement"]]; source="使用者提供結算價"
            else:
                raw=fetch_soybean_futures("3mo","1d")[["日期","Close"]].rename(columns={"日期":"date","Close":"settlement"}); source="Yahoo ZS=F 日收盤代理（可能含換月跳空）"
            raw["date"]=pd.to_datetime(raw["date"],utc=True).dt.tz_localize(None).dt.normalize()
            raw["settlement"]=pd.to_numeric(raw["settlement"],errors="raise")
            if len(raw)<2 or raw.isna().any().any() or raw["date"].duplicated().any() or not np.isfinite(raw["settlement"]).all() or (raw["settlement"]<=0).any():
                raise ValueError("需至少兩筆有效、正值且日期不重複的結算價")
            raw=raw.sort_values("date")
            ledger=daily_margin(raw.itertuples(index=False,name=None),dn,di,dm)
            st.session_state["daily_margin_result"]=(ledger,source,dn*di)
        except Exception as exc:
            st.error(f"每日結算失敗：{exc}")
    if "daily_margin_result" in st.session_state:
        ledger,source,initial_cash=st.session_state["daily_margin_result"]
        st.caption(source+"；假設每日補足至初始保證金，不提領盈餘，不含手續費及滑價。此資金模擬獨立於月均回測。")
        a,b,c=st.columns(3)
        a.metric("累計追加保證金",f"US$ {ledger['追加保證金'].sum():,.2f}")
        b.metric("總投入保證金資金",f"US$ {initial_cash+ledger['追加保證金'].sum():,.2f}")
        c.metric("累計期貨損益",f"US$ {ledger['每日損益'].sum():,.2f}")
        st.line_chart(ledger.set_index("日期")[["保證金餘額","累計追加"]])
        st.dataframe(ledger,hide_index=True,width="stretch")
        st.download_button("下載每日結算 CSV",ledger.to_csv(index=False).encode("utf-8-sig"),"daily_margin.csv","text/csv")
    report_result = st.session_state.get("soybean_backtest_result")
    if report_result and "winner" in report_result:
        st.subheader("一鍵產生避險決策報告")
        st.caption("下載最近一次成功回測的 PDF 報告（含採購設定、推薦策略、價格及基差圖表）。")
        try:
            st.download_button("下載避險決策報告 PDF", build_hedge_pdf(report_result), file_name="soybean_hedge_report.pdf", mime="application/pdf", key="hedge_pdf_download")
        except Exception as exc:
            st.error(f"PDF 報告產生失敗：{exc}")
    st.warning("研究限制：USDA NASS 為月均農民收取價格，非實際採購報價；ZS=F 為連續期貨代理，"
               "未追蹤指定到期合約與換月損益。此為真實公開資料的月度基差代理回測，"
               "並非逐筆可交易的精確避險績效。另須注意 USDA 數據公布延遲與修訂，不能用於即時交易決策。")
    st.caption("資料來源：USDA ERS Oil Crops Yearbook（美國大豆農場月均價格）；Yahoo Finance ZS=F。另合併 USDA NASS Agricultural Prices 月度補充 CSV；官方月報自動檢查，CSV 為備援。")
