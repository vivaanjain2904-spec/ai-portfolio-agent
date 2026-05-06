"""
Vivaan.io — AI Portfolio Agent Dashboard
Run: streamlit run dashboard.py
"""
import streamlit as st
import pandas as pd
import yfinance as yf
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
from pathlib import Path
import subprocess, json, sys, os, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import config

# ─────────────────────────────────────────────
st.set_page_config(page_title="Vivaan · Portfolio Agent",
                   page_icon="📈", layout="wide",
                   initial_sidebar_state="collapsed")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=DM+Mono:wght@400;500&display=swap');

:root{
  --bg:#020705;--bg2:#060d08;--card:#0b130e;--card2:#101a12;
  --border:#182618;--border2:#213320;
  --mint:#34f093;--mintd:#22c46e;--mintdim:rgba(52,240,147,.1);
  --red:#ff4d6d;--reddim:rgba(255,77,109,.1);
  --white:#edf3ee;--white2:#b8cfc0;--muted:#4a6654;--muted2:#2e4237;
}

html,body,[data-testid="stAppViewContainer"],[data-testid="stMain"],.main{
  background:var(--bg)!important;}
[data-testid="stSidebar"]{background:var(--bg2)!important;border-right:1px solid var(--border);}
*{font-family:'Space Grotesk',sans-serif!important;}
p,li,span,td,th,div{color:var(--white);}
h1,h2,h3,h4{color:var(--white);}
#MainMenu,footer,header,[data-testid="stToolbar"]{visibility:hidden;display:none;}
.block-container{padding:1.6rem 2.6rem 5rem!important;max-width:1440px!important;}
::-webkit-scrollbar{width:3px;height:3px;}
::-webkit-scrollbar-thumb{background:var(--border2);border-radius:2px;}

/* HEADER */
.hdr{display:flex;align-items:center;justify-content:space-between;
  padding-bottom:1.1rem;border-bottom:1px solid var(--border);margin-bottom:1.4rem;}
.hdr-logo{font-size:.95rem;font-weight:800;letter-spacing:.2em;
  text-transform:uppercase;color:var(--mint);
  text-shadow:0 0 28px rgba(52,240,147,.35);}
.hdr-time{font-family:'DM Mono',monospace!important;font-size:.72rem;
  color:var(--muted);letter-spacing:.04em;}

/* NAV PILLS */
.stButton>button{
  background:transparent!important;border:1px solid var(--border)!important;
  border-radius:100px!important;color:var(--muted)!important;
  font-size:.68rem!important;font-weight:700!important;
  letter-spacing:.12em!important;text-transform:uppercase!important;
  padding:.38rem 0!important;width:100%!important;transition:all .18s!important;}
.stButton>button:hover{border-color:var(--border2)!important;
  color:var(--white2)!important;background:var(--card)!important;}

/* KPI CARDS */
.kpi-row{display:flex;gap:.7rem;margin-bottom:1.6rem;flex-wrap:wrap;}
.kpi{flex:1;min-width:140px;
  background:linear-gradient(145deg,var(--card),var(--card2));
  border:1px solid var(--border);border-radius:16px;padding:1.1rem 1.35rem;
  position:relative;overflow:hidden;transition:border-color .2s,transform .15s;}
.kpi::after{content:'';position:absolute;top:0;left:0;right:0;height:1px;
  background:linear-gradient(90deg,transparent,rgba(52,240,147,.18),transparent);}
.kpi:hover{border-color:var(--border2);transform:translateY(-1px);}
.kpi-lbl{font-size:.6rem;letter-spacing:.15em;text-transform:uppercase;
  color:var(--muted);margin-bottom:.28rem;}
.kpi-val{font-size:1.45rem;font-weight:700;color:var(--white);line-height:1.1;letter-spacing:-.02em;}
.kpi-sub{font-size:.68rem;color:var(--muted);margin-top:.22rem;
  font-family:'DM Mono',monospace!important;}
.up{color:var(--mint)!important;}
.dn{color:var(--red)!important;}

/* SECTION HEADS */
.sh{font-size:.6rem;font-weight:700;letter-spacing:.18em;text-transform:uppercase;
  color:var(--muted);border-bottom:1px solid var(--border);
  padding-bottom:.5rem;margin:1.6rem 0 .9rem;
  display:flex;align-items:center;gap:.45rem;}
.sh::before{content:'';display:inline-block;width:3px;height:9px;
  background:var(--mint);border-radius:2px;}

/* HOLDINGS TABLE */
.ht{width:100%;border-collapse:collapse;}
.ht th{font-size:.58rem;letter-spacing:.13em;text-transform:uppercase;
  color:var(--muted);padding:.45rem .75rem;border-bottom:1px solid var(--border);text-align:right;}
.ht th:first-child{text-align:left;}
.ht td{font-family:'DM Mono',monospace!important;font-size:.8rem;
  padding:.7rem .75rem;border-bottom:1px solid var(--border);
  color:var(--white2);text-align:right;}
.ht td:first-child{text-align:left;font-family:'Space Grotesk',sans-serif!important;
  font-weight:700;color:var(--white);}
.ht tr:hover td{background:var(--card2);}
.tk{display:inline-block;background:var(--card2);border:1px solid var(--border2);
  border-radius:7px;padding:.18rem .5rem;font-size:.76rem;font-weight:800;
  color:var(--white);letter-spacing:.04em;}
.bw{display:flex;align-items:center;gap:.4rem;justify-content:flex-end;}
.bb{height:3px;border-radius:2px;opacity:.75;}

/* ALERTS */
.al-sell{background:var(--reddim);border:1px solid rgba(255,77,109,.22);
  border-left:3px solid var(--red);border-radius:10px;
  padding:.75rem 1.1rem;margin:.35rem 0;font-size:.82rem;}
.al-buy{background:var(--mintdim);border:1px solid rgba(52,240,147,.18);
  border-left:3px solid var(--mint);border-radius:10px;
  padding:.75rem 1.1rem;margin:.35rem 0;font-size:.82rem;}
.al-ok{background:var(--card);border:1px solid var(--border);
  border-radius:10px;padding:.75rem 1.1rem;font-size:.82rem;color:var(--muted);}

/* METRICS GRID (Apple Stocks style) */
.mg{display:grid;grid-template-columns:repeat(auto-fill,minmax(88px,1fr));
  gap:1px;background:var(--border);border:1px solid var(--border);
  border-radius:12px;overflow:hidden;margin:.6rem 0 1.4rem;}
.mc{background:var(--card);padding:.7rem .85rem;transition:background .15s;}
.mc:hover{background:var(--card2);}
.mv{font-family:'DM Mono',monospace!important;font-size:.82rem;
  font-weight:500;color:var(--white2);}
.mk{font-size:.55rem;letter-spacing:.13em;text-transform:uppercase;
  color:var(--muted);margin-top:.18rem;}

/* NEWS */
.nc{background:linear-gradient(145deg,var(--card),var(--card2));
  border:1px solid var(--border);border-radius:12px;
  padding:.9rem 1.1rem;margin-bottom:.55rem;
  transition:border-color .2s,transform .15s;position:relative;overflow:hidden;}
.nc::after{content:'';position:absolute;top:0;left:0;right:0;height:1px;
  background:linear-gradient(90deg,transparent,rgba(52,240,147,.1),transparent);}
.nc:hover{border-color:var(--border2);transform:translateY(-1px);}
.nh{font-size:.83rem;font-weight:600;color:var(--white);
  margin-bottom:.22rem;line-height:1.38;}
.nm{font-size:.65rem;color:var(--muted);
  font-family:'DM Mono',monospace!important;}
.ns{color:var(--mint);}

/* SCREENER */
.buy-b{background:var(--mintdim);color:var(--mint);
  border:1px solid rgba(52,240,147,.22);border-radius:5px;
  padding:.13rem .5rem;font-size:.68rem;font-weight:700;}
.sel-b{background:var(--reddim);color:var(--red);
  border:1px solid rgba(255,77,109,.22);border-radius:5px;
  padding:.13rem .5rem;font-size:.68rem;font-weight:700;}
.hld-b{background:var(--card2);color:var(--muted);
  border:1px solid var(--border2);border-radius:5px;
  padding:.13rem .5rem;font-size:.68rem;font-weight:700;}

/* BACKTEST */
.bs{background:linear-gradient(145deg,var(--card),var(--card2));
  border:1px solid var(--border);border-radius:14px;
  padding:1.2rem 1.4rem;text-align:center;
  position:relative;overflow:hidden;}
.bs::after{content:'';position:absolute;top:0;left:0;right:0;height:1px;
  background:linear-gradient(90deg,transparent,rgba(52,240,147,.15),transparent);}
.bv{font-size:1.4rem;font-weight:800;}
.bl{font-size:.58rem;letter-spacing:.13em;text-transform:uppercase;
  color:var(--muted);margin-top:.22rem;}

/* AGENT */
.cfg{background:var(--card);border:1px solid var(--border);
  border-radius:14px;overflow:hidden;margin-bottom:1.2rem;}
.cfg-r{display:flex;justify-content:space-between;align-items:center;
  padding:.7rem 1.2rem;border-bottom:1px solid var(--border);font-size:.83rem;}
.cfg-r:last-child{border-bottom:none;}
.cfg-k{color:var(--muted);font-size:.63rem;letter-spacing:.12em;text-transform:uppercase;}
.on{color:var(--mint);font-weight:700;font-family:'DM Mono',monospace!important;}
.off{color:var(--muted);font-family:'DM Mono',monospace!important;}

/* LOG VIEWER */
.log{background:#020705;border:1px solid var(--border);border-radius:10px;
  padding:.9rem 1rem;font-family:'DM Mono',monospace!important;
  font-size:.72rem;line-height:1.7;max-height:320px;overflow-y:auto;
  white-space:pre-wrap;color:#7aab8a;}

/* LINK BUTTON */
[data-testid="stLinkButton"] a{
  background:var(--card2)!important;border:1px solid var(--border2)!important;
  border-radius:8px!important;color:var(--mint)!important;
  font-size:.68rem!important;font-weight:700!important;letter-spacing:.08em!important;
  text-transform:uppercase!important;padding:.32rem .8rem!important;
  text-decoration:none!important;display:block;text-align:center;
  margin-top:.4rem;transition:all .2s;}
[data-testid="stLinkButton"] a:hover{
  border-color:var(--mint)!important;background:var(--mintdim)!important;}

/* INPUTS */
[data-baseweb="select"]>div{background:var(--card)!important;
  border-color:var(--border)!important;border-radius:10px!important;}
[data-baseweb="select"] span{color:var(--white)!important;}
[data-baseweb="input"]>div{background:var(--card)!important;
  border-color:var(--border)!important;}
[data-baseweb="input"] input{color:var(--white)!important;}
.stSlider [role="slider"]{background:var(--mint)!important;
  box-shadow:0 0 8px rgba(52,240,147,.4)!important;}
.stSlider [data-testid="stSliderTrackFill"]{background:var(--mint)!important;}
label[data-testid="stWidgetLabel"] p{color:var(--muted)!important;
  font-size:.68rem!important;letter-spacing:.1em!important;text-transform:uppercase!important;}
[data-testid="stCode"]{background:var(--card)!important;
  border:1px solid var(--border)!important;border-radius:10px!important;}
[data-testid="stCode"] pre{background:transparent!important;}
[data-testid="stCode"] code{color:var(--mint)!important;font-size:.8rem!important;}
[data-testid="stDataFrame"]{border:1px solid var(--border)!important;
  border-radius:10px!important;overflow:hidden;}

/* FOOTER */
.ftr{text-align:center;margin-top:3.5rem;padding-top:1.1rem;
  border-top:1px solid var(--border);font-size:.6rem;
  letter-spacing:.18em;text-transform:uppercase;color:var(--muted2);}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  CONSTANTS
# ─────────────────────────────────────────────
PAGES = ["Overview","Charts","Screener","Backtest","News","Agent"]
ICONS = {"Overview":"🏠","Charts":"📈","Screener":"🔍",
         "Backtest":"⚡","News":"📰","Agent":"⚙️"}
PM = {"1D":"1d","1W":"5d","1M":"1mo","3M":"3mo","6M":"6mo","1Y":"1y","2Y":"2y"}
IM = {"1D":"5m","1W":"30m","1M":"1d","3M":"1d","6M":"1d","1Y":"1wk","2Y":"1wk"}
_DIR     = Path(os.path.dirname(os.path.abspath(__file__)))
LOG_FILE = _DIR / "agent.log"
RT_FILE  = _DIR / "runtime.json"

if "page" not in st.session_state:
    st.session_state.page = "Overview"

# ─────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────
def fp(v):  return f"${v:,.2f}" if isinstance(v,(int,float)) else "—"
def fpp(v): return f"{v:+.2f}%"
def clr(v): return "up" if v>=0 else "dn"

def resolve(raw, base, mult):
    """Convert fractional stop/target to dollar price.
    mult<1 means stop-loss context (price BELOW entry).
    mult>1 means take-profit context (price ABOVE entry).
    """
    if raw is None: return base * mult
    if 0 < raw < 1:
        return base * (1 - raw) if mult < 1 else base * (1 + raw)
    return raw  # already a dollar price

def ago(ts):
    if not ts: return ""
    try:
        from datetime import timezone
        if isinstance(ts,str):
            dt = datetime.fromisoformat(ts.replace("Z","+00:00"))
            diff = datetime.now(timezone.utc)-dt
        else:
            diff = datetime.now()-datetime.fromtimestamp(float(ts))
        h = int(diff.total_seconds()//3600)
        return f"{h}h ago" if h<24 else f"{diff.days}d ago"
    except: return ""

def sparkline(prices, up=True):
    if not prices or len(prices)<2: return ""
    mn,mx = min(prices),max(prices)
    rng = mx-mn or 1
    w,h = 72,24
    pts = [f"{i/(len(prices)-1)*w:.1f},{h-(p-mn)/rng*h:.1f}" for i,p in enumerate(prices)]
    c = "#34f093" if up else "#ff4d6d"
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}"><polyline points="{" ".join(pts)}" fill="none" stroke="{c}" stroke-width="1.5" stroke-linejoin="round"/></svg>'

def fmt_vol(v):
    if not v: return "—"
    if v>=1e9: return f"{v/1e9:.2f}B"
    if v>=1e6: return f"{v/1e6:.1f}M"
    return f"{v:,.0f}"

def fmt_cap(v):
    if not v: return "—"
    if v>=1e12: return f"${v/1e12:.2f}T"
    if v>=1e9:  return f"${v/1e9:.1f}B"
    return f"${v/1e6:.0f}M"

def read_rt():
    try: return json.loads(RT_FILE.read_text())
    except: return {"auto_trade": getattr(config,"AUTO_TRADE",False),
                    "use_ml":     getattr(config,"USE_ML_SIGNAL",False)}

def write_rt(d):
    RT_FILE.write_text(json.dumps(d, indent=2))

@st.cache_data(ttl=60)
def get_quote(tk):
    try:
        h = yf.Ticker(tk).history(period="5d",interval="1d")
        if len(h)<2: return None
        p = float(h["Close"].iloc[-1])
        pr= float(h["Close"].iloc[-2])
        pct=(p-pr)/pr*100
        fi=yf.Ticker(tk).fast_info
        return {"price":p,"pct":pct,
                "hi52":float(getattr(fi,"year_high",0) or 0),
                "lo52":float(getattr(fi,"year_low",0)  or 0)}
    except: return None

@st.cache_data(ttl=120)
def get_hist(tk,period,interval):
    return yf.Ticker(tk).history(period=period,interval=interval).reset_index()

@st.cache_data(ttl=300)
def get_fund(tk):
    try:
        info=yf.Ticker(tk).info or {}
        return {
            "open":   info.get("open")    or info.get("regularMarketOpen",0),
            "high":   info.get("dayHigh") or info.get("regularMarketDayHigh",0),
            "low":    info.get("dayLow")  or info.get("regularMarketDayLow",0),
            "vol":    info.get("volume")  or info.get("regularMarketVolume",0),
            "avgvol": info.get("averageVolume",0),
            "mcap":   info.get("marketCap",0),
            "pe":     info.get("trailingPE",0),
            "eps":    info.get("trailingEps",0),
            "beta":   info.get("beta",0),
            "hi52":   info.get("fiftyTwoWeekHigh",0),
            "lo52":   info.get("fiftyTwoWeekLow",0),
        }
    except: return {}

@st.cache_data(ttl=300)
def get_news(tk):
    try:
        raw=yf.Ticker(tk).news or []
        out=[]
        for item in raw[:6]:
            if "content" in item and isinstance(item["content"],dict):
                c=item["content"]
                out.append({"title":c.get("title",""),"publisher":(c.get("provider") or {}).get("displayName",""),
                             "link":(c.get("canonicalUrl") or {}).get("url",""),
                             "ts":c.get("pubDate",0),"thumb":""})
            else:
                out.append({"title":item.get("title",""),"publisher":item.get("publisher",""),
                             "link":item.get("link",""),"ts":item.get("providerPublishTime",0),
                             "thumb":((item.get("thumbnail") or {}).get("resolutions") or [{}])[0].get("url","")})
        return [x for x in out if x["title"]]
    except: return []

def make_chart(tk,period,interval,entry=None,stop=None,tgt=None,h=340):
    df=get_hist(tk,period,interval)
    if df.empty: return None
    xc="Datetime" if "Datetime" in df.columns else "Date"
    up=float(df["Close"].iloc[-1])>=float(df["Close"].iloc[0])
    lc="#34f093" if up else "#ff4d6d"
    fc="rgba(52,240,147,.06)" if up else "rgba(255,77,109,.06)"
    fig=go.Figure()
    if period=="1d":
        fig.add_trace(go.Scatter(x=df[xc],y=df["Close"],mode="lines",
            line=dict(color=lc,width=2),fill="tozeroy",fillcolor=fc,
            hovertemplate="%{x|%H:%M}  $%{y:.2f}<extra></extra>"))
    else:
        fig.add_trace(go.Candlestick(x=df[xc],
            open=df["Open"],high=df["High"],low=df["Low"],close=df["Close"],
            increasing=dict(line=dict(color="#34f093"),fillcolor="rgba(52,240,147,.3)"),
            decreasing=dict(line=dict(color="#ff4d6d"),fillcolor="rgba(255,77,109,.3)")))
        if "Volume" in df.columns:
            fig.add_trace(go.Bar(x=df[xc],y=df["Volume"],
                marker_color="rgba(52,240,147,.09)",yaxis="y2",
                hovertemplate="%{y:,.0f}<extra>Vol</extra>"))
    for y,c,lbl in [(entry,"#666","Entry"),(stop,"#ff4d6d","Stop"),(tgt,"#34f093","Target")]:
        if y and y>0:
            fig.add_hline(y=y,line=dict(color=c,width=1,dash="dash"),
                annotation_text=lbl,annotation_font=dict(color=c,size=10))
    fig.update_layout(height=h,margin=dict(l=0,r=0,t=6,b=0),
        paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=False,zeroline=False,color="#4a6654",
            tickfont=dict(size=10,family="DM Mono"),rangeslider=dict(visible=False)),
        yaxis=dict(showgrid=True,gridcolor="rgba(24,38,24,.8)",zeroline=False,
            color="#4a6654",tickfont=dict(size=10,family="DM Mono"),
            tickprefix="$",side="right"),
        yaxis2=dict(overlaying="y",side="left",showgrid=False,
            showticklabels=False,domain=[0,.18]),
        hovermode="x unified",showlegend=False,
        hoverlabel=dict(bgcolor="#101a12",bordercolor="#213320",
            font=dict(color="#edf3ee",family="DM Mono",size=12)))
    return fig

# ─────────────────────────────────────────────
#  DATA
# ─────────────────────────────────────────────
portfolio = config.PORTFOLIO
quotes    = {tk:q for tk in portfolio if (q:=get_quote(tk))}
rt        = read_rt()

# ─────────────────────────────────────────────
#  HEADER
# ─────────────────────────────────────────────
now = datetime.now().strftime("%a %b %d, %Y  %I:%M %p")
st.markdown(
    f'<div class="hdr">'
    f'<div class="hdr-logo">VIVAAN.IO &nbsp;·&nbsp; Portfolio Agent</div>'
    f'<div class="hdr-time">{now}</div>'
    f'</div>',
    unsafe_allow_html=True
)

# ─────────────────────────────────────────────
#  NAV
# ─────────────────────────────────────────────
nav = st.columns(len(PAGES))
for i,pg in enumerate(PAGES):
    with nav[i]:
        if st.button(f"{ICONS[pg]}  {pg}", key=f"n_{pg}"):
            st.session_state.page=pg; st.rerun()
st.markdown("<div style='height:.8rem'></div>", unsafe_allow_html=True)
page = st.session_state.page

# ─────────────────────────────────────────────
#  SHARED CALCS
# ─────────────────────────────────────────────
if quotes:
    tklist = list(quotes.keys())
    prices  = [quotes[tk]["price"] for tk in tklist]
    entries = [portfolio[tk].get("entry_price", quotes[tk]["price"]) for tk in tklist]
    qtys    = [portfolio[tk].get("quantity",1) for tk in tklist]
    vals    = [p*q for p,q in zip(prices,qtys)]
    pnls    = [(p-e)/e*100 if e else 0 for p,e in zip(prices,entries)]
    days    = [quotes[tk]["pct"] for tk in tklist]
    total   = sum(vals)
    avg_pnl = sum(pnls)/len(pnls)
    avg_day = sum(days)/len(days)
    winners = sum(1 for x in pnls if x>0)
    losers  = sum(1 for x in pnls if x<0)

# ─────────────────────────────────────────────
#  PAGE: OVERVIEW
# ─────────────────────────────────────────────
if page=="Overview":
    if not quotes: st.error("No data. Check connection."); st.stop()

    # KPIs
    mode_lbl = "PAPER" if "paper" in config.ALPACA_BASE_URL else "LIVE"
    at_lbl   = "ON" if rt.get("auto_trade") else "OFF"
    kpis=[
        ("Portfolio Value", fp(total),      f"{fpp(avg_day)} today",    clr(avg_day)),
        ("Avg P&L",         fpp(avg_pnl),   f"{winners}W · {losers}L",  clr(avg_pnl)),
        ("Positions",       str(len(quotes)),"tracked live",             ""),
        ("Auto-Trade",      at_lbl,          mode_lbl+" mode",           "on" if rt.get("auto_trade") else "off"),
    ]
    html='<div class="kpi-row">'
    for l,v,s,c in kpis:
        html+=f'<div class="kpi"><div class="kpi-lbl">{l}</div><div class="kpi-val {c}">{v}</div><div class="kpi-sub">{s}</div></div>'
    html+="</div>"
    st.markdown(html, unsafe_allow_html=True)

    # Alerts
    st.markdown('<div class="sh">🚨 Alerts</div>', unsafe_allow_html=True)
    alerts=""
    for tk,s in portfolio.items():
        if tk not in quotes: continue
        p=quotes[tk]["price"]; e=s.get("entry_price",p) or p
        stp=resolve(s.get("stop_loss"),   e, 0.92)
        tgt=resolve(s.get("take_profit"), e, 1.15)
        pnl=(p-e)/e*100 if e else 0
        if   p<=stp: alerts+=f'<div class="al-sell">🔴 <b>{tk}</b> hit stop-loss &nbsp;{fp(p)} ≤ {fp(stp)} &nbsp;·&nbsp; {fpp(pnl)}</div>'
        elif p>=tgt: alerts+=f'<div class="al-buy">🟢 <b>{tk}</b> hit take-profit &nbsp;{fp(p)} ≥ {fp(tgt)} &nbsp;·&nbsp; {fpp(pnl)}</div>'
    st.markdown(alerts if alerts else '<div class="al-ok">✅ All positions within stop / target range</div>',
                unsafe_allow_html=True)

    # Holdings table
    st.markdown('<div class="sh">Holdings</div>', unsafe_allow_html=True)
    rows=""
    for tk in tklist:
        q=quotes[tk]; s=portfolio[tk]
        e=s.get("entry_price",q["price"]) or q["price"]
        qty=s.get("quantity",1)
        stp=resolve(s.get("stop_loss"),   e, 0.92)
        tgt=resolve(s.get("take_profit"), e, 1.15)
        pnl=(q["price"]-e)/e*100 if e else 0
        val=q["price"]*qty
        bw=min(abs(pnl)/20*52,52); bc="#34f093" if pnl>=0 else "#ff4d6d"
        try:
            sp_df=get_hist(tk,"10d","1d")
            spark=sparkline(sp_df["Close"].tolist() if not sp_df.empty else [], up=q["pct"]>=0)
        except: spark=""
        rows+=f"""<tr>
          <td><span class="tk">{tk}</span></td>
          <td style="padding:.4rem">{spark}</td>
          <td>{fp(q['price'])}</td>
          <td class="{clr(q['pct'])}">{fpp(q['pct'])}</td>
          <td>{fp(e)}</td>
          <td class="{clr(pnl)}"><div class="bw"><div class="bb" style="width:{bw:.0f}px;background:{bc}"></div>{fpp(pnl)}</div></td>
          <td>{qty}</td>
          <td>{fp(val)}</td>
          <td style="color:#ff4d6d">{fp(stp)}</td>
          <td style="color:#34f093">{fp(tgt)}</td>
          <td style="font-size:.72rem;color:#4a6654">{fp(q['lo52'])} – {fp(q['hi52'])}</td>
        </tr>"""
    st.markdown(f"""<table class="ht"><thead><tr>
      <th>Ticker</th><th>7D</th><th>Price</th><th>Day</th><th>Entry</th>
      <th>P&L</th><th>Qty</th><th>Value</th><th>Stop</th><th>Target</th><th>52W Range</th>
    </tr></thead><tbody>{rows}</tbody></table>""", unsafe_allow_html=True)

    # P&L chart
    st.markdown('<div class="sh">P&L by Position</div>', unsafe_allow_html=True)
    df_b=pd.DataFrame({"Ticker":tklist,"P&L %":pnls})
    fig_b=px.bar(df_b,x="Ticker",y="P&L %",color="P&L %",
                 color_continuous_scale=["#ff4d6d","#101a12","#34f093"],
                 color_continuous_midpoint=0,text="P&L %")
    fig_b.update_traces(texttemplate="%{text:+.1f}%",textposition="outside")
    fig_b.update_layout(height=280,showlegend=False,coloraxis_showscale=False,
        paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=0,r=0,t=8,b=0),
        xaxis=dict(color="#4a6654",tickfont=dict(family="Space Grotesk",size=11)),
        yaxis=dict(showgrid=True,gridcolor="rgba(24,38,24,.7)",color="#4a6654",
            tickfont=dict(family="DM Mono",size=10),ticksuffix="%"))
    st.plotly_chart(fig_b, width='stretch')

# ─────────────────────────────────────────────
#  PAGE: CHARTS
# ─────────────────────────────────────────────
elif page=="Charts":
    if not quotes: st.error("No data."); st.stop()
    c1,c2=st.columns([3,1])
    with c1:
        tf=st.radio("Timeframe",list(PM.keys()),index=2,horizontal=True,key="tf")
    with c2:
        stk=st.selectbox("Focus ticker",list(quotes.keys()),key="stk")
    period=PM[tf]; interval=IM[tf]

    # Featured
    st.markdown(f'<div class="sh">{stk} · {tf}</div>', unsafe_allow_html=True)
    q=quotes[stk]; s=portfolio[stk]
    e=s.get("entry_price",q["price"]) or q["price"]
    pnl=(q["price"]-e)/e*100 if e else 0
    stp=resolve(s.get("stop_loss"),   e, 0.92)
    tgt=resolve(s.get("take_profit"), e, 1.15)
    st.markdown(f"""
    <div style="display:flex;gap:2rem;align-items:baseline;margin-bottom:.5rem">
      <span style="font-size:1.9rem;font-weight:800">{fp(q['price'])}</span>
      <span class="{clr(q['pct'])}" style="font-family:'DM Mono',monospace;font-size:.88rem">{fpp(q['pct'])} today</span>
      <span class="{clr(pnl)}"      style="font-family:'DM Mono',monospace;font-size:.88rem">{fpp(pnl)} P&L</span>
    </div>""", unsafe_allow_html=True)
    fig=make_chart(stk,period,interval,e,stp,tgt,h=380)
    if fig: st.plotly_chart(fig,width='stretch')

    # Metrics grid
    f=get_fund(stk)
    if f:
        mets=[("Open",fp(f["open"]) if f["open"] else "—"),
              ("High",fp(f["high"]) if f["high"] else "—"),
              ("Low", fp(f["low"])  if f["low"]  else "—"),
              ("Vol", fmt_vol(f["vol"])),
              ("Avg Vol",fmt_vol(f["avgvol"])),
              ("Mkt Cap",fmt_cap(f["mcap"])),
              ("P/E",  f"{f['pe']:.1f}"  if f["pe"]  else "—"),
              ("EPS",  f"${f['eps']:.2f}" if f["eps"] else "—"),
              ("Beta", f"{f['beta']:.2f}" if f["beta"]else "—"),
              ("52W H",fp(f["hi52"]) if f["hi52"] else "—"),
              ("52W L",fp(f["lo52"]) if f["lo52"] else "—")]
        cells="".join(f'<div class="mc"><div class="mv">{v}</div><div class="mk">{k}</div></div>' for k,v in mets)
        st.markdown(f'<div class="mg">{cells}</div>', unsafe_allow_html=True)

    # News for ticker
    news=get_news(stk)
    if news:
        st.markdown(f'<div class="sh">News · {stk}</div>', unsafe_allow_html=True)
        nc1,nc2=st.columns(2)
        for i,item in enumerate(news[:4]):
            with (nc1 if i%2==0 else nc2):
                th=f'<img src="{item["thumb"]}" style="width:68px;height:50px;object-fit:cover;border-radius:6px;flex-shrink:0">' if item.get("thumb") else ""
                st.markdown(f"""<div class="nc">
                  <div style="margin-bottom:.3rem"><span class="tk" style="font-size:.65rem">{stk}</span></div>
                  <div style="display:flex;gap:.7rem;align-items:flex-start">
                    <div style="flex:1;min-width:0"><div class="nh">{item['title']}</div>
                    <div class="nm" style="margin-top:.2rem"><span class="ns">{item['publisher']}</span>&nbsp;·&nbsp;{ago(item['ts'])}</div></div>
                    {th}
                  </div></div>""", unsafe_allow_html=True)
                if item.get("link"): st.link_button("Read →", item["link"], use_container_width=True)

    # All other tickers grid
    st.markdown('<div class="sh">All Positions</div>', unsafe_allow_html=True)
    others=[tk for tk in tklist if tk!=stk]
    for i in range(0,len(others),2):
        cl,cr=st.columns(2)
        for col,idx in [(cl,i),(cr,i+1)]:
            if idx>=len(others): break
            tk2=others[idx]; q2=quotes[tk2]; s2=portfolio[tk2]
            e2=s2.get("entry_price",q2["price"]) or q2["price"]
            p2=(q2["price"]-e2)/e2*100 if e2 else 0
            with col:
                st.markdown(f"""
                <div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:.25rem">
                  <span style="font-size:.98rem;font-weight:800">{tk2}</span>
                  <span style="font-family:'DM Mono',monospace;font-size:.85rem">{fp(q2['price'])}</span>
                </div>
                <div style="display:flex;gap:1rem;margin-bottom:.45rem">
                  <span class="{clr(q2['pct'])}" style="font-size:.73rem;font-family:'DM Mono',monospace">{fpp(q2['pct'])} today</span>
                  <span class="{clr(p2)}" style="font-size:.73rem;font-family:'DM Mono',monospace">{fpp(p2)} P&L</span>
                </div>""", unsafe_allow_html=True)
                f2=make_chart(tk2,period,interval,
                              s2.get("entry_price"),
                              resolve(s2.get("stop_loss"),e2,.92),
                              resolve(s2.get("take_profit"),e2,1.15),h=230)
                if f2: st.plotly_chart(f2,width='stretch')

# ─────────────────────────────────────────────
#  PAGE: SCREENER
# ─────────────────────────────────────────────
elif page=="Screener":
    st.markdown('<div class="sh">S&P 500 ML Screener</div>', unsafe_allow_html=True)
    OUT=Path("screener_results")
    csvs=sorted(OUT.glob("*.csv"),reverse=True) if OUT.exists() else []
    if csvs:
        df_s=pd.read_csv(csvs[0])
        st.markdown(f'<span style="font-size:.68rem;color:#4a6654;font-family:DM Mono,monospace">Last run: {csvs[0].stem}</span>',
                    unsafe_allow_html=True)
        tk_col=next((c for c in df_s.columns if "tick" in c.lower() or c.lower()=="symbol"),df_s.columns[0])
        pb_col=next((c for c in df_s.columns if "prob" in c.lower() or "drop" in c.lower()),None)
        sg_col=next((c for c in df_s.columns if "signal" in c.lower()),None)

        buys  = int((df_s[pb_col]<.35).sum()) if pb_col else 0
        sells = int((df_s[pb_col]>.65).sum()) if pb_col else 0
        k1,k2,k3=st.columns(3)
        k1.metric("Scanned",len(df_s)); k2.metric("Buy Signals",buys); k3.metric("Sell / Avoid",sells)

        st.markdown('<div class="sh">Results</div>', unsafe_allow_html=True)
        cf1,cf2=st.columns([3,1])
        with cf1: srch=st.text_input("Search","",placeholder="e.g. AAPL",label_visibility="collapsed",key="ss")
        with cf2: flt=st.selectbox("Filter",["All","Buy (<35%)","Sell (>65%)"],key="sf",label_visibility="collapsed")

        view=df_s.copy()
        if srch: view=view[view[tk_col].str.contains(srch.upper(),na=False)]
        if pb_col and flt=="Buy (<35%)":  view=view[view[pb_col]<.35]
        elif pb_col and flt=="Sell (>65%)": view=view[view[pb_col]>.65]

        rows=""
        for _,row in view.head(60).iterrows():
            tk2=str(row[tk_col])
            if pb_col:
                p=float(row[pb_col])
                bdg=f'<span class="buy-b">BUY</span>'  if p<.35 else \
                    (f'<span class="sel-b">SELL</span>' if p>.65 else f'<span class="hld-b">HOLD</span>')
                pb_td=f'<td style="font-family:DM Mono,monospace">{p:.3f}</td>'
            else: bdg=""; pb_td=""
            rows+=f"<tr><td><span class='tk'>{tk2}</span></td>{pb_td}<td>{bdg}</td></tr>"
        pb_th='<th>Drop Prob</th>' if pb_col else ""
        st.markdown(f'<table class="ht"><thead><tr><th>Ticker</th>{pb_th}<th>Signal</th></tr></thead><tbody>{rows}</tbody></table>',
                    unsafe_allow_html=True)
        if len(view)>60: st.caption(f"Showing 60 of {len(view)}")
    else:
        st.markdown('<div class="al-ok">No results yet. Run the screener first.</div>', unsafe_allow_html=True)
        if st.button("▶ Run Screener Now"):
            with st.spinner("Scanning S&P 500… a few minutes"):
                try:
                    r=subprocess.run(["python","screener.py"],capture_output=True,text=True,timeout=300)
                    if r.returncode==0: st.success("Done! Refresh page."); st.cache_data.clear()
                    else: st.error(r.stderr[:400])
                except Exception as ex: st.error(str(ex))

# ─────────────────────────────────────────────
#  PAGE: BACKTEST
# ─────────────────────────────────────────────
elif page=="Backtest":
    st.markdown('<div class="sh">Strategy Backtester</div>', unsafe_allow_html=True)
    st.markdown('<span style="font-size:.75rem;color:#4a6654">ML strategy vs buy-and-hold on 5Y historical data</span>',
                unsafe_allow_html=True)
    c1,c2,c3=st.columns(3)
    with c1: bt_tk=st.selectbox("Ticker",list(portfolio.keys()),key="btk")
    with c2: cap=st.number_input("Starting Capital ($)",value=10000,step=1000,key="btc")
    with c3: thr=st.slider("ML Sell Threshold",0.5,0.9,0.65,0.05,key="btt")

    if st.button("▶ Run Backtest"):
        with st.spinner(f"Backtesting {bt_tk}…"):
            try:
                from backtest import backtest
                import numpy as np
                result=backtest(bt_tk,initial_capital=float(cap),ml_threshold=float(thr))
                if isinstance(result,dict):
                    scalars=[(k,v) for k,v in result.items()
                             if isinstance(v,(int,float)) or (isinstance(v,str) and len(v)<40)]
                    st.markdown('<div class="sh">Results</div>', unsafe_allow_html=True)
                    if scalars:
                        cols2=st.columns(min(len(scalars),5))
                        for i,(k,v) in enumerate(scalars[:5]):
                            with cols2[i]:
                                is_p=any(x in k.lower() for x in ["pct","return","alpha","gain","loss","perf"])
                                disp=f"{v:+.2f}%" if is_p and isinstance(v,float) else (f"{v:,.2f}" if isinstance(v,float) else str(v))
                                cls2="up" if isinstance(v,(int,float)) and v>0 else ("dn" if isinstance(v,(int,float)) and v<0 else "")
                                st.markdown(f'<div class="bs"><div class="bv {cls2}">{disp}</div><div class="bl">{k.replace("_"," ")}</div></div>',
                                            unsafe_allow_html=True)
                    for k in ["trades","trade_log"]:
                        if k in result and result[k]:
                            st.markdown('<div class="sh">Trade Log</div>', unsafe_allow_html=True)
                            try:
                                def cl(v):
                                    if isinstance(v,(np.floating,np.integer)): return round(float(v),4)
                                    try: import pandas as _pd; return str(v) if isinstance(v,_pd.Timestamp) else v
                                    except: return str(v)
                                clean=[{ck:cl(cv) for ck,cv in row.items()} for row in result[k]]
                                df_t=pd.DataFrame(clean)
                                for c_ in df_t.columns:
                                    if "price" in c_.lower():
                                        df_t[c_]=df_t[c_].apply(lambda x:f"${float(x):.2f}" if isinstance(x,(int,float)) else x)
                                    elif "prob" in c_.lower():
                                        df_t[c_]=df_t[c_].apply(lambda x:f"{float(x):.3f}" if isinstance(x,(int,float)) else x)
                                st.dataframe(df_t.head(60),use_container_width=True,hide_index=True)
                            except Exception as ex: st.warning(f"Trade log parse error: {ex}")
                            break
                else:
                    cls2="up" if isinstance(result,(int,float)) and result>0 else "dn"
                    st.markdown(f'<div class="bs" style="max-width:180px"><div class="bv {cls2}">{result:+.2f}%</div><div class="bl">Total Return</div></div>',
                                unsafe_allow_html=True)
            except Exception as ex:
                st.error(f"Backtest error: {ex}")
                st.info("Train models first: `python train_all.py`")

    st.markdown('<div class="sh">Price History · Reference</div>', unsafe_allow_html=True)
    fig_r=make_chart(bt_tk,"2y","1wk",h=260)
    if fig_r: st.plotly_chart(fig_r,width='stretch')

# ─────────────────────────────────────────────
#  PAGE: NEWS
# ─────────────────────────────────────────────
elif page=="News":
    st.markdown('<div class="sh">Market News · All Positions</div>', unsafe_allow_html=True)
    sel=st.selectbox("Ticker",["All"]+list(quotes.keys()),index=0,key="nf",label_visibility="hidden")

    if sel=="All":
        feed=[]
        for tk in quotes:
            for item in get_news(tk):
                item["_tk"]=tk; feed.append(item)
        feed.sort(key=lambda x:x.get("ts",0) if isinstance(x.get("ts",0),(int,float)) else 0,reverse=True)
    else:
        feed=[dict(item,_tk=sel) for item in get_news(sel)]

    if not feed:
        st.markdown('<div class="al-ok">No news right now.</div>', unsafe_allow_html=True)
    else:
        nc1,nc2=st.columns(2)
        for i,item in enumerate(feed[:20]):
            with (nc1 if i%2==0 else nc2):
                tk_=item.get("_tk","")
                th=f'<img src="{item["thumb"]}" style="width:68px;height:50px;object-fit:cover;border-radius:6px;flex-shrink:0">' if item.get("thumb") else ""
                st.markdown(f"""<div class="nc">
                  <div style="margin-bottom:.3rem"><span class="tk" style="font-size:.65rem">{tk_}</span></div>
                  <div style="display:flex;gap:.7rem;align-items:flex-start">
                    <div style="flex:1;min-width:0">
                      <div class="nh">{item['title']}</div>
                      <div class="nm" style="margin-top:.2rem"><span class="ns">{item['publisher']}</span>&nbsp;·&nbsp;{ago(item['ts'])}</div>
                    </div>{th}
                  </div></div>""", unsafe_allow_html=True)
                if item.get("link"): st.link_button("Read →", item["link"], use_container_width=True)

# ─────────────────────────────────────────────
#  PAGE: AGENT
# ─────────────────────────────────────────────
elif page=="Agent":
    # ── Status + Toggle ──
    st.markdown('<div class="sh">Agent Controls</div>', unsafe_allow_html=True)

    at_on = rt.get("auto_trade", False)
    ml_on = rt.get("use_ml",     False)

    c1,c2,c3=st.columns(3)
    with c1:
        st.markdown(f"""<div class="cfg"><div class="cfg-r">
          <span class="cfg-k">Auto-Trade</span>
          <span class="{'on' if at_on else 'off'}">{'● ON' if at_on else '○ OFF'}</span>
        </div></div>""", unsafe_allow_html=True)
        if st.button("Toggle Auto-Trade", key="tog_at"):
            rt["auto_trade"] = not at_on; write_rt(rt); st.rerun()
    with c2:
        st.markdown(f"""<div class="cfg"><div class="cfg-r">
          <span class="cfg-k">ML Signal</span>
          <span class="{'on' if ml_on else 'off'}">{'● ON' if ml_on else '○ OFF'}</span>
        </div></div>""", unsafe_allow_html=True)
        if st.button("Toggle ML Signal", key="tog_ml"):
            rt["use_ml"] = not ml_on; write_rt(rt); st.rerun()
    with c3:
        mode = "PAPER" if "paper" in config.ALPACA_BASE_URL else "🔴 LIVE"
        st.markdown(f"""<div class="cfg"><div class="cfg-r">
          <span class="cfg-k">Trading Mode</span>
          <span class="off">{mode}</span>
        </div></div>""", unsafe_allow_html=True)

    # ── Start/Stop agent ──
    st.markdown('<div class="sh">Run Agent</div>', unsafe_allow_html=True)
    ca,cb,cc=st.columns(3)
    with ca:
        if st.button("▶ Start Agent"):
            subprocess.Popen(
                f"python main.py >> {LOG_FILE} 2>&1",
                shell=True, cwd=str(_DIR)
            )
            st.success("Agent started! Check log below.")
    with cb:
        if st.button("⏹ Stop Agent"):
            subprocess.run("pkill -f 'python main.py'", shell=True)
            st.warning("Stop signal sent.")
    with cc:
        if st.button("🗑 Clear Log"):
            if LOG_FILE.exists(): LOG_FILE.write_text("")
            st.success("Log cleared.")

    # ── Live log ──
    st.markdown('<div class="sh">Live Agent Log</div>', unsafe_allow_html=True)
    if LOG_FILE.exists():
        lines = LOG_FILE.read_text().strip().split("\n")
        last50 = "\n".join(lines[-50:]) if lines else "(empty)"
    else:
        last50 = "No log yet. Click ▶ Start Agent to begin."
    st.markdown(f'<div class="log">{last50}</div>', unsafe_allow_html=True)
    if st.button("🔄 Refresh Log"):
        st.rerun()

    # ── Config ──
    st.markdown('<div class="sh">Configuration</div>', unsafe_allow_html=True)
    cfg_items=[
        ("Check Interval",  f"{getattr(config,'CHECK_INTERVAL',60)}s"),
        ("Alpaca Endpoint", config.ALPACA_BASE_URL),
        ("ML Threshold",    str(getattr(config,"ML_THRESHOLD","0.65"))),
    ]
    cfg_html="".join(f'<div class="cfg-r"><span class="cfg-k">{k}</span><span class="off">{v}</span></div>' for k,v in cfg_items)
    st.markdown(f'<div class="cfg">{cfg_html}</div>', unsafe_allow_html=True)

    # ── Portfolio settings ──
    st.markdown('<div class="sh">Portfolio Settings</div>', unsafe_allow_html=True)
    rows=""
    for tk,s in portfolio.items():
        e=s.get("entry_price"); qty=s.get("quantity","—")
        raw_stp=s.get("stop_loss"); raw_tgt=s.get("take_profit")
        e_=e or 0
        ep=fp(e) if e else "—"
        sp=f"{raw_stp*100:.0f}% stop"   if raw_stp and raw_stp<1 else (fp(raw_stp) if raw_stp else "—")
        tp=f"{raw_tgt*100:.0f}% target" if raw_tgt and raw_tgt<1 else (fp(raw_tgt) if raw_tgt else "—")
        sp_d=fp(e_*(1-raw_stp))   if e_ and raw_stp and raw_stp<1 else ""
        tp_d=fp(e_*(1+raw_tgt)) if e_ and raw_tgt and raw_tgt<1 else ""
        rows+=f"""<tr>
          <td><span class="tk">{tk}</span></td>
          <td>{ep}</td>
          <td style="color:#ff4d6d">{sp}<br><span style="font-size:.68rem;opacity:.6">{sp_d}</span></td>
          <td style="color:#34f093">{tp}<br><span style="font-size:.68rem;opacity:.6">{tp_d}</span></td>
          <td>{qty}</td>
        </tr>"""
    st.markdown(f"""<table class="ht"><thead><tr>
      <th>Ticker</th><th>Entry</th><th>Stop Loss</th><th>Take Profit</th><th>Qty</th>
    </tr></thead><tbody>{rows}</tbody></table>""", unsafe_allow_html=True)

    st.markdown('<div class="sh">Terminal Commands</div>', unsafe_allow_html=True)
    st.code("python main.py          # monitoring agent\npython train_all.py     # train ML models\npython screener.py      # run S&P screener\npython backtest.py      # backtest a ticker", language="bash")

# ─────────────────────────────────────────────
#  FOOTER
# ─────────────────────────────────────────────
st.markdown('<div class="ftr">VIVAAN.IO · AI Portfolio Agent · Paper Trading Mode · Data via yfinance (15-min delay)</div>',
            unsafe_allow_html=True)
