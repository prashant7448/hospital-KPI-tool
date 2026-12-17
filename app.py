import json
from datetime import date, datetime, timedelta
import pandas as pd, plotly.express as px, streamlit as st
from unikpi.engine import Workspace
from unikpi.connectors import build_sql_url, ManualConnector
from unikpi.export import to_excel
from unikpi.auth import require_login, allowed_pages, dept_ok
from unikpi.ui import CSS, LOGO, NAV_ICONS, kpi_cards_html, stats_html, attention_html, status_of

st.set_page_config(page_title="UniKPI - Universal KPI Connector", page_icon="📊", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)
if "ws" not in st.session_state: st.session_state.ws = Workspace()
ws: Workspace = st.session_state.ws
user = require_login()

st.sidebar.markdown(LOGO, unsafe_allow_html=True)
page = st.sidebar.radio("Menu", allowed_pages(user), format_func=lambda p: f"{NAV_ICONS.get(p, '•')}   {p}", label_visibility="collapsed")
st.sidebar.markdown(f'<div class="sbmap"><b>{len(ws.mappings)} / {len(ws.catalog)}</b> KPIs mapped</div>', unsafe_allow_html=True)
if st.sidebar.button("🔄 Config reload", width="stretch"): ws.reload(); st.rerun()
if user:
    st.sidebar.markdown(f'<div class="sbuser"><b>{user.get("name", user["username"])}</b><br>{user["role"].title()}</div>', unsafe_allow_html=True)
    if st.sidebar.button("Logout", width="stretch"):
        st.session_state.pop("auth_user", None); st.rerun()

# ------------------------------------------------------------------ Dashboard
if page == "Dashboard":
    now = datetime.now()
    st.markdown(f'<div class="ph"><div><h1>KPI Dashboard</h1><div class="sub">NABH indicators</div></div><div class="rf"><span></span>Last refreshed {now:%d %b, %H:%M}</div></div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns([2, 2, 3])
    dr = c1.date_input("Date range", (date.today().replace(day=1) - timedelta(days=180), date.today()))
    eds = sorted({k["edition"] for k in ws.catalog.values()})
    ed = c2.multiselect("Edition", eds, default=eds)
    deps = sorted({k["department"] for k in ws.catalog.values() if k["edition"] in ed and dept_ok(user, k["department"])})
    dp = c3.multiselect("Department", deps, default=deps)
    ids = [i for i, m in ws.mappings.items() if i in ws.catalog and ws.catalog[i]["edition"] in ed and ws.catalog[i]["department"] in dp and dept_ok(user, ws.catalog[i]["department"])]
    if len(dr) != 2: st.stop()
    if not ids: st.info("Koi mapped KPI nahi mila. 'KPI Mapping' page par KPI ko source se jodein."); st.stop()
    with st.spinner("KPIs compute ho rahe hain..."):
        df = ws.compute_range(ids, dr[0], dr[1])
    errs = df[df.status == "error"].drop_duplicates("kpi_id")
    ok = df[df.status == "ok"]
    last_period = ok.period.max() if not ok.empty else None
    rows, attention = [], []
    for kid in ok.kpi_id.unique():
        d = ok[ok.kpi_id == kid].sort_values("period")
        if d.iloc[-1].period != last_period: continue
        r = d.iloc[-1]; m = ws.mappings.get(kid) or {}
        lower = m.get("higher_is_better") is False
        tgt = None if pd.isna(r.target) else float(r.target)
        delta = float(r.value - d.iloc[-2].value) if len(d) > 1 else None
        rows.append(dict(kpi_id=kid, name=r["name"], value=float(r.value), numerator=r.numerator, denominator=r.denominator, unit=r.unit, target=tgt, delta=delta, series=[float(x) for x in d.value], lower_better=lower))
        cls, _ = status_of(r.value, tgt, lower)
        if cls == "warn": attention.append((kid, r["name"], f"{r.value:.1f} / target {tgt:g}", "warn", abs(tgt - r.value) / (tgt or 1)))
    for _, e in errs.iterrows(): attention.append((e.kpi_id, e["name"], "Data error: query check karein", "bad", 9))
    attention.sort(key=lambda t: -t[4])
    n_on = sum(1 for r in rows if status_of(r["value"], r["target"], r["lower_better"])[0] == "good")
    n_below = sum(1 for r in rows if status_of(r["value"], r["target"], r["lower_better"])[0] == "warn")
    st.markdown(stats_html([(f"{len(ws.mappings)} / {len(ws.catalog)}", "KPIs mapped", "#2563eb"), (n_on, "On target", "#16803c"), (n_below, "Below target", "#b45309"), (len(errs), "Data errors", "#c0262d" if len(errs) else "#5b6b84")]), unsafe_allow_html=True)
    if rows: st.markdown(kpi_cards_html(rows), unsafe_allow_html=True)
    else: st.info("Is date range mein koi data nahi mila.")
    left, right = st.columns([1.7, 1])
    with left:
        st.markdown('<div class="panel" style="padding-bottom:4px"><h3>Trend</h3><div class="mu">Monthly value (KPI chuniye)</div></div>', unsafe_allow_html=True)
        tg = {r['kpi_id'] for r in rows if r['target'] is not None}
        opts = sorted(ok.kpi_id.unique(), key=lambda i: (i not in tg, i))
        pick = st.multiselect("KPIs in chart", opts, default=opts[:3], format_func=lambda i: f"{i} · {ws.catalog[i]['name'][:40]}", label_visibility="collapsed")
        if pick:
            fig = px.line(ok[ok.kpi_id.isin(pick)], x="period", y="value", color="name", markers=True, color_discrete_sequence=["#2563eb", "#16803c", "#b45309", "#7c3aed", "#0891b2", "#c0262d"])
            fig.update_traces(line=dict(width=2.6), marker=dict(size=7, line=dict(width=2, color="#fff")), hovertemplate="%{y:.1f}<extra>%{fullData.name}</extra>")
            fig.update_layout(height=360, margin=dict(l=8, r=8, t=10, b=8), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#fff", hovermode="x unified",
                              legend=dict(orientation="h", y=1.12, x=0, title=None), xaxis=dict(title=None, showgrid=False), yaxis=dict(title=None, gridcolor="#e6ebf3"),
                              font=dict(family="Inter, Segoe UI, sans-serif", color="#10243e"))
            st.plotly_chart(fig, width="stretch")
    with right:
        st.markdown(attention_html([a[:4] for a in attention[:6]]), unsafe_allow_html=True)
    with st.expander("Data table"):
        st.dataframe(df[["kpi_id", "name", "department", "period", "numerator", "denominator", "value", "unit", "status"]], width="stretch", hide_index=True)
    st.download_button("⬇  Export Excel report", to_excel(df), f"KPI_Report_{date.today()}.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", type="primary")
    if len(errs):
        with st.expander("Errors"):
            for _, r in errs.iterrows(): st.code(f"{r.kpi_id}: {r.error}")

# ------------------------------------------------------------------ Connections
elif page == "Connections":
    st.title("Connections")
    st.write("Yahan har data source jodiye: hospital database, SQL Server, Excel, CSV, website/API.")
    for name, cfg in list(ws.connections.items()):
        with st.expander(f"{name}  ·  {cfg['kind']}"):
            st.json({k: ("***" if "pass" in k.lower() else v) for k, v in cfg.items()})
            a, b, c = st.columns(3)
            if a.button("Test", key=f"t{name}"):
                ok, msg = ws.connector(name).test(); (st.success if ok else st.error)(msg)
            if b.button("Tables dikhao", key=f"s{name}"):
                try: st.write(ws.connector(name).tables())
                except Exception as e: st.error(e)
            if c.button("Delete", key=f"d{name}"): ws.connections.pop(name); ws.save_connections(); st.rerun()
    st.subheader("➕ Naya connection")
    kind = st.selectbox("Source type", ["SQL Server", "MySQL / MariaDB", "PostgreSQL", "Oracle", "SQLite", "Excel / CSV file ya folder", "Website / REST API (JSON)", "Manual entry"])
    name = st.text_input("Connection ka naam (jaise hims_main)")
    cfg = None
    if kind in ("SQL Server", "MySQL / MariaDB", "PostgreSQL", "Oracle", "SQLite"):
        k = dict(zip(["SQL Server", "MySQL / MariaDB", "PostgreSQL", "Oracle", "SQLite"], ["sqlserver", "mysql", "postgres", "oracle", "sqlite"]))[kind]
        c1, c2 = st.columns(2)
        host = c1.text_input("Host / Server") if k != "sqlite" else ""
        port = c2.text_input("Port (optional)") if k != "sqlite" else ""
        dbn = st.text_input("Database naam" if k != "sqlite" else "SQLite file path")
        user = st.text_input("User (Windows auth ke liye khali chhodein)") if k != "sqlite" else ""
        pw = st.text_input("Password", type="password") if k != "sqlite" else ""
        st.caption("Tip: password config file mein na rakhein - environment variable use karein, jaise ${DB_PASSWORD}.")
        if st.button("Save connection") and name:
            cfg = dict(kind="sql", url=build_sql_url(k, host, port, dbn, user, pw))
    elif kind.startswith("Excel"):
        path = st.text_input("File ya folder ka path"); 
        if st.button("Save connection") and name: cfg = dict(kind="file", path=path)
    elif kind.startswith("Website"):
        url = st.text_input("API URL"); jp = st.text_input("JSON path (optional, jaise data.records)")
        hdr = st.text_area("Headers JSON (optional)", '{"Authorization": "Bearer ${API_TOKEN}"}')
        if st.button("Save connection") and name: cfg = dict(kind="api", url=url, json_path=jp, headers=json.loads(hdr or "{}"))
    else:
        if st.button("Save connection") and name: cfg = dict(kind="manual", path="data/manual_entries.csv")
    if cfg: ws.connections[name] = cfg; ws.save_connections(); st.success("Saved"); st.rerun()
    st.divider(); st.subheader("🔎 SQL playground")
    if ws.connections:
        src = st.selectbox("Source", list(ws.connections), key="pg_src")
        sql = st.text_area("SQL", "SELECT 1", height=100)
        if st.button("Run"):
            try: st.dataframe(ws.connector(src).query(sql, {"start": "2000-01-01", "end": "2100-01-01"}).head(200))
            except Exception as e: st.error(e)

# ------------------------------------------------------------------ KPI Mapping
elif page == "KPI Mapping":
    st.title("KPI Mapping")
    st.write("NABH KPI ko apne data se jodiye: numerator aur denominator ki query likhiye. `:start` aur `:end` automatically month ki dates se bharte hain.")
    f1, f2 = st.columns(2)
    dep = f1.selectbox("Department", ["All"] + sorted({k["department"] for k in ws.catalog.values()}))
    opts = [i for i, k in ws.catalog.items() if dep == "All" or k["department"] == dep]
    kid = f2.selectbox("KPI", opts, format_func=lambda i: f"{'✅' if i in ws.mappings else '⬜'} {i} · {ws.catalog[i]['name'][:70]}")
    k = ws.catalog[kid]; cur = ws.mappings.get(kid, {})
    with st.container(border=True):
        st.markdown(f"**{k['name']}**  \n{k['definition'] or ''}")
        st.markdown(f"Numerator: *{k['numerator_label']}*  \nDenominator: *{k['denominator_label'] or '—'}*  \nMultiplier: ×{k['multiplier']} · Unit: {k['unit']} · {k['frequency']}")
        if k.get("his_guide"): st.caption("HIS guide: " + k["his_guide"][:400])
    names = list(ws.connections)
    if not names: st.warning("Pehle Connections page par source jodiye."); st.stop()
    src = st.selectbox("Data source", names, index=names.index(cur["source"]) if cur.get("source") in names else 0)
    is_manual = ws.connections[src]["kind"] == "manual"
    if not is_manual:
        with st.expander("Tables / columns dekhein"):
            try:
                for t in ws.connector(src).tables()[:60]: st.write(f"**{t}**: " + ", ".join(ws.connector(src).columns(t)))
            except Exception as e: st.error(e)
        num = st.text_area("Numerator SQL (ek hi number return kare)", cur.get("numerator", ""), height=90)
        den = st.text_area("Denominator SQL (khali = sirf count/sum)", cur.get("denominator", "") or "", height=90)
    else:
        st.info("Manual source: values 'Manual Entry' page par har mahine bhari jaati hain.")
        num = den = ""
    c1, c2 = st.columns(2)
    mult = c1.number_input("Multiplier", value=float(cur.get("multiplier", k["multiplier"] or 1)))
    tgt = c2.number_input("Target (0 = none)", value=float(cur.get("target") or 0))
    tm = st.date_input("Test month", date.today().replace(day=1) - timedelta(days=1))
    b1, b2, b3 = st.columns(3)
    entry = dict(source=src, multiplier=mult, **({} if is_manual else dict(numerator=num, **({"denominator": den} if den.strip() else {}))), **({"target": tgt} if tgt else {}))
    if b1.button("▶ Test"):
        old = ws.mappings.get(kid); ws.mappings[kid] = entry
        import calendar
        r = ws.compute(kid, tm.replace(day=1), tm.replace(day=calendar.monthrange(tm.year, tm.month)[1]), tm.strftime("%Y-%m"))
        if old is None: ws.mappings.pop(kid)
        else: ws.mappings[kid] = old
        (st.error if r["status"] == "error" else st.success)(f"{r['status']}: numerator={r['numerator']}, denominator={r['denominator']}, value={r['value']}  {r['error'] or ''}")
    if b2.button("💾 Save mapping"): ws.mappings[kid] = entry; ws.save_mappings(); st.success("Saved")
    if b3.button("🗑 Mapping hatao") and kid in ws.mappings: ws.mappings.pop(kid); ws.save_mappings(); st.rerun()

# ------------------------------------------------------------------ Manual entry
elif page == "Manual Entry":
    st.title("Manual / Audit Entry")
    st.write("Jo KPI system se nahi nikalte (audit, observation, mock drill wagairah), unki monthly values yahan bharein. KPI Mapping mein source = manual rakhein.")
    mans = [n for n, c in ws.connections.items() if c["kind"] == "manual"]
    if not mans: st.warning("Connections mein 'Manual entry' source jodiye."); st.stop()
    mc: ManualConnector = ws.connector(mans[0])
    ids = [i for i, m in ws.mappings.items() if m.get("source") in mans] or list(ws.catalog)
    kid = st.selectbox("KPI", ids, format_func=lambda i: f"{i} · {ws.catalog[i]['name'][:70]}")
    c1, c2, c3 = st.columns(3)
    per = c1.text_input("Period (YYYY-MM)", date.today().strftime("%Y-%m"))
    n = c2.number_input("Numerator", value=0.0); d = c3.number_input("Denominator (0 = nahi)", value=0.0)
    rem = st.text_input("Remarks")
    if st.button("Save entry"): mc.save_entry(kid, per, n, d or None, rem); st.success("Saved")
    st.dataframe(mc.load().sort_values(["kpi_id", "period"]), width="stretch", hide_index=True)

# ------------------------------------------------------------------ Catalog
else:
    st.title("NABH KPI Catalog")
    df = pd.DataFrame([k for k in ws.catalog.values() if dept_ok(user, k["department"])])
    df["mapped"] = df.id.isin(ws.mappings)
    q = st.text_input("Search")
    if q: df = df[df.apply(lambda r: q.lower() in " ".join(map(str, r.values)).lower(), axis=1)]
    st.dataframe(df[["id", "mapped", "edition", "department", "name", "numerator_label", "denominator_label", "multiplier", "unit", "frequency"]], width="stretch", hide_index=True)
