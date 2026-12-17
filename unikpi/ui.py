"""Look & feel (Navy Sidebar design) + hover/click animations. Sirf CSS/HTML; calculation yahan nahi hoti."""
import html as _h
import pandas as pd

CSS = """
<style>
:root{--ac:#2563eb;--navy:#0f2a4a;--navy2:#1c3d68;--bg:#edf1f7;--tx:#10243e;--mu:#5b6b84;--bd:#dde4ee;--good:#16803c;--warn:#b45309;--bad:#c0262d;--shadow:0 2px 6px rgba(16,36,62,.07)}
html{scroll-behavior:smooth}
.stApp{background:var(--bg)}
#MainMenu,footer{visibility:hidden}
header[data-testid="stHeader"]{background:transparent}
.block-container{padding-top:2.2rem;max-width:1500px}
h1,h2,h3{letter-spacing:-.3px;color:var(--tx)}
/* ---------- sidebar ---------- */
section[data-testid="stSidebar"]{background:var(--navy)}
section[data-testid="stSidebar"] *{color:#b8c7de}
section[data-testid="stSidebar"] [role="radiogroup"]{gap:4px}
section[data-testid="stSidebar"] [role="radiogroup"] label{padding:10px 14px;border-radius:9px;width:100%;cursor:pointer;transition:background .18s,transform .18s}
section[data-testid="stSidebar"] [role="radiogroup"] label:hover{background:rgba(255,255,255,.09);transform:translateX(5px)}
section[data-testid="stSidebar"] [role="radiogroup"] label:hover *{color:#fff}
section[data-testid="stSidebar"] [role="radiogroup"] label:active{transform:translateX(5px) scale(.97)}
section[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){background:var(--navy2);box-shadow:inset 3px 0 0 #5b9bff}
section[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) *{color:#fff;font-weight:600}
section[data-testid="stSidebar"] [data-testid="stRadioOption"]>div>div:first-child{display:none}
section[data-testid="stSidebar"] [data-testid="stRadioOption"] p{font-size:15px;color:#c9d6ea}
section[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"]{background:var(--navy2);box-shadow:inset 3px 0 0 #5b9bff}
section[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] p{color:#fff;font-weight:600}
section[data-testid="stSidebar"] .stButton>button{background:transparent;border:1px solid #2c4b75;color:#b8c7de;border-radius:9px;transition:all .18s}
section[data-testid="stSidebar"] .stButton>button:hover{background:rgba(255,255,255,.1);border-color:#5b9bff;color:#fff;transform:translateY(-2px)}
section[data-testid="stSidebar"] hr{border-color:#25456f}
.brand{display:flex;align-items:center;gap:11px;margin:4px 4px 22px;font-size:21px;font-weight:700;color:#fff}
.brand i{width:32px;height:32px;border-radius:9px;background:linear-gradient(135deg,#3b82f6,#2563eb);display:inline-flex;align-items:center;justify-content:center;box-shadow:0 4px 12px rgba(37,99,235,.45);transition:transform .3s}
.brand:hover i{transform:rotate(-8deg) scale(1.08)}
.brand i svg{width:18px;height:18px}
.sbuser{margin:18px 6px 8px;padding-top:14px;border-top:1px solid #25456f;font-size:13px;line-height:1.55}
.sbuser b{color:#fff}
.sbmap{margin:6px;padding:10px 12px;border-radius:9px;background:rgba(255,255,255,.06);font-size:13px}
.sbmap b{color:#fff;font-size:16px}
/* ---------- page header ---------- */
.ph{display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:14px;animation:up .45s ease both}
.ph h1{font-size:30px;font-weight:700;margin:0;padding:0}
.ph .sub{color:var(--mu);font-size:14px;margin-top:2px}
.ph .rf{color:var(--mu);font-size:13px}
.ph .rf span{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--good);margin-right:7px;animation:pulse 2s infinite}
@keyframes pulse{0%{box-shadow:0 0 0 0 rgba(22,128,60,.5)}70%{box-shadow:0 0 0 8px rgba(22,128,60,0)}100%{box-shadow:0 0 0 0 rgba(22,128,60,0)}}
/* ---------- inputs ---------- */
div[data-baseweb="select"]>div,.stDateInput>div>div,.stTextInput>div>div,.stTextArea textarea,.stNumberInput>div>div{background:#fff!important;border-radius:9px!important;border:1px solid var(--bd)!important;transition:border-color .18s,box-shadow .18s}
div[data-baseweb="select"]>div:hover,.stDateInput>div>div:hover,.stTextInput>div>div:hover,.stTextArea textarea:hover{border-color:var(--ac)!important;box-shadow:0 0 0 3px rgba(37,99,235,.12)}
span[data-baseweb="tag"]{background:#e8effd!important;border-radius:6px!important}
span[data-baseweb="tag"] *{color:var(--ac)!important}
.stApp label p{color:var(--mu);font-size:13px;font-weight:500}
.stButton>button,.stDownloadButton>button,.stFormSubmitButton>button{border-radius:9px;border:1px solid var(--bd);transition:transform .16s,box-shadow .16s,background .16s,border-color .16s;font-weight:600}
.stButton>button:hover,.stDownloadButton>button:hover,.stFormSubmitButton>button:hover{transform:translateY(-2px);box-shadow:0 8px 18px rgba(37,99,235,.2);border-color:var(--ac)}
.stButton>button:active,.stDownloadButton>button:active,.stFormSubmitButton>button:active{transform:translateY(0) scale(.97)}
.stDownloadButton>button[kind="primary"],.stButton>button[kind="primary"]{background:var(--ac);color:#fff;border-color:var(--ac)}
[data-testid="stExpander"]{background:#fff;border:1px solid var(--bd)!important;border-radius:10px;transition:box-shadow .2s}
[data-testid="stExpander"]:hover{box-shadow:var(--shadow)}
[data-testid="stDataFrame"]{border-radius:10px;overflow:hidden;border:1px solid var(--bd)}
/* ---------- tiles & cards ---------- */
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin:6px 0 16px}
.stile{background:#fff;border:1px solid var(--bd);border-radius:10px;padding:15px 18px;box-shadow:var(--shadow);transition:transform .2s,box-shadow .2s;animation:up .5s ease both}
.stile:hover{transform:translateY(-3px);box-shadow:0 10px 22px rgba(16,36,62,.12)}
.stile .sv{font-size:28px;font-weight:700;letter-spacing:-.5px}
.stile .sl{color:var(--mu);font-size:13px}
.kgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin:0 0 18px}
.kcard{--c:var(--mu);position:relative;overflow:hidden;background:#fff;border:1px solid var(--bd);border-top:3px solid var(--c);border-radius:10px;padding:15px 18px 14px;box-shadow:var(--shadow);transition:transform .22s ease,box-shadow .22s ease,border-color .22s;animation:up .55s ease both;cursor:pointer}
.kcard::after{content:"";position:absolute;left:0;right:0;bottom:0;height:3px;background:var(--c);transform:scaleX(0);transform-origin:left;transition:transform .35s ease}
.kcard:hover{transform:translateY(-6px);box-shadow:0 16px 32px rgba(16,36,62,.16);border-color:var(--c)}
.kcard:hover::after{transform:scaleX(1)}
.kcard:active{transform:translateY(-2px) scale(.985)}
.kcard.good{--c:var(--good)}.kcard.warn{--c:var(--warn)}.kcard.bad{--c:var(--bad)}
.kcard .ct{display:flex;justify-content:space-between;align-items:center}
.kcard .code{font-size:12px;font-weight:600;color:var(--mu);letter-spacing:.4px}
.pill{font-size:11.5px;font-weight:600;padding:3px 10px;border-radius:99px;transition:transform .2s}
.kcard:hover .pill{transform:scale(1.08)}
.pill.good{color:var(--good);background:#e6f5ec}.pill.warn{color:var(--warn);background:#fdf1de}.pill.bad{color:var(--bad);background:#fdeaea}.pill.mu{color:var(--mu);border:1px solid var(--bd)}
.kcard .nm{font-size:14.5px;font-weight:600;margin:8px 0 4px;color:var(--tx);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.kcard .val{font-size:34px;font-weight:700;letter-spacing:-1px;color:var(--tx);line-height:1.15;transition:color .2s}
.kcard:hover .val{color:var(--c)}
.kcard .unit{font-size:13px;font-weight:500;color:var(--mu);margin-left:6px;letter-spacing:0}
.kcard .row{display:flex;justify-content:space-between;align-items:center;font-size:13px;margin-top:3px;color:var(--mu)}
.kcard .dl.up{color:var(--good);font-weight:600}.kcard .dl.dn{color:var(--bad);font-weight:600}
.spk{overflow:visible}
.spk .ar{opacity:.12;transition:opacity .3s}
.kcard:hover .spk .ar{opacity:.22}
.spk .ln{stroke-dasharray:1;stroke-dashoffset:1;animation:draw 1.1s ease .25s forwards;transition:stroke-width .2s}
.kcard:hover .spk .ln{stroke-width:3.2}
.spk .dt{transition:r .2s}.kcard:hover .spk .dt{r:5}
@keyframes draw{to{stroke-dashoffset:0}}
@keyframes up{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
/* ---------- panels ---------- */
.panel{background:#fff;border:1px solid var(--bd);border-radius:10px;padding:16px 20px;box-shadow:var(--shadow);animation:up .6s ease both}
.panel h3{font-size:16px;margin:0 0 2px;padding:0}
.panel .mu{color:var(--mu);font-size:13px;margin-bottom:8px}
.arow{display:flex;gap:12px;padding:11px 10px;margin:0 -10px;border-bottom:1px solid var(--bd);font-size:13.5px;border-radius:8px;transition:background .15s,transform .15s;cursor:pointer}
.arow:last-child{border-bottom:0}
.arow:hover{background:#eef4ff;transform:translateX(4px)}
.arow .dot{width:9px;height:9px;border-radius:50%;margin-top:6px;flex:none}
.arow .mu2{color:var(--mu);font-size:12.5px}
@media (max-width:1100px){.kgrid,.stats{grid-template-columns:repeat(2,1fr)}}
@media (max-width:640px){.kgrid,.stats{grid-template-columns:1fr}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}.spk .ln{stroke-dashoffset:0}}
</style>
"""

LOGO = '<div class="brand"><i><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg></i>UniKPI</div>'
NAV_ICONS = {"Dashboard": "▦", "Connections": "⛓", "KPI Mapping": "⇄", "Manual Entry": "✎", "KPI Catalog": "☰"}

def esc(s): return _h.escape(str(s))

def unit_text(u):
    u = str(u or "")
    return "%" if "ercent" in u.replace(" ", "") or u.lower() == "percentage" else u.replace("\n", " ")[:20]

def sparkline(vals, w=130, h=36):
    if len(vals) < 2: return ""
    lo, hi = min(vals), max(vals); rng = (hi - lo) or 1
    pts = [(2 + i * (w - 4) / (len(vals) - 1), h - 4 - (v - lo) / rng * (h - 10)) for i, v in enumerate(vals)]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = d + f" L{pts[-1][0]:.1f},{h} L{pts[0][0]:.1f},{h} Z"
    return (f'<svg class="spk" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><path class="ar" d="{area}" fill="#2563eb"/>'
            f'<path class="ln" pathLength="1" d="{d}" fill="none" stroke="#2563eb" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle class="dt" cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="3.4" fill="#2563eb"/></svg>')

def status_of(value, target, lower_better=False):
    if target is None or pd.isna(target): return "mu", "No target"
    ok = value <= target if lower_better else value >= target
    return ("good", "On target") if ok else ("warn", "Below target" if not lower_better else "Above target")

def kpi_cards_html(rows):
    """rows: list of dict(kpi_id,name,value,numerator,denominator,unit,target,delta,series,lower_better)"""
    out = ""
    for i, r in enumerate(rows):
        cls, label = status_of(r["value"], r["target"], r["lower_better"])
        d = r["delta"]
        dl = ""
        if d is not None:
            good_dir = (d <= 0) if r["lower_better"] else (d >= 0)
            dl = f'<span class="dl {"up" if good_dir else "dn"}">{"▲" if d >= 0 else "▼"} {abs(d):.1f}</span>'
        tgt = f'<span>Target {r["target"]:g}</span>' if r["target"] is not None and not pd.isna(r["target"]) else "<span></span>"
        den = "-" if r["denominator"] is None or pd.isna(r["denominator"]) else f'{r["denominator"]:g}'
        tip = esc(f'{r["numerator"]:g} / {den}  ·  {r["name"]}')
        out += (f'<div class="kcard {cls if cls != "mu" else ""}" title="{tip}" style="animation-delay:{i*55}ms">'
                f'<div class="ct"><span class="code">{esc(r["kpi_id"])}</span><span class="pill {cls}">{label}</span></div>'
                f'<div class="nm">{esc(r["name"])}</div><div class="val">{r["value"]:,.1f}<span class="unit">{esc(unit_text(r["unit"]))}</span></div>'
                f'<div class="row">{dl or "<span></span>"}<span>vs last month</span></div>'
                f'<div class="row" style="margin-top:6px">{sparkline(r["series"])}{tgt}</div></div>')
    return f'<div class="kgrid">{out}</div>'

def stats_html(items):
    return '<div class="stats">' + "".join(
        f'<div class="stile" style="animation-delay:{i*50}ms"><div class="sv" style="color:{c}">{esc(v)}</div><div class="sl">{esc(l)}</div></div>'
        for i, (v, l, c) in enumerate(items)) + "</div>"

def attention_html(items):
    if not items:
        body = '<div class="arow"><span class="dot" style="background:var(--good)"></span><div>Sab targeted KPIs target par hain.</div></div>'
    else:
        body = "".join(f'<div class="arow"><span class="dot" style="background:var(--{k})"></span><div><b>{esc(c)}</b> {esc(n)}<div class="mu2">{esc(d)}</div></div></div>' for c, n, d, k in items)
    return f'<div class="panel"><h3>Needs attention</h3><div class="mu">Target se peeche ya error wale KPIs</div>{body}</div>'
