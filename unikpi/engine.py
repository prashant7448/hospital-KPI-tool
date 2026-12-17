"""KPI engine: catalog + connections + mappings -> monthly KPI values."""
from __future__ import annotations
import yaml, calendar
from datetime import date
from pathlib import Path
import pandas as pd
from .connectors import make_connector, ManualConnector

ROOT = Path(__file__).resolve().parent.parent

def load_yaml(p, default=None):
    p = Path(p)
    return yaml.safe_load(p.read_text(encoding="utf-8")) or default if p.exists() else default

def save_yaml(p, obj):
    Path(p).write_text(yaml.safe_dump(obj, allow_unicode=True, sort_keys=False, width=120), encoding="utf-8")

class Workspace:
    def __init__(self, root=ROOT):
        self.root = Path(root)
        self.catalog_path = self.root / "catalog/nabh_kpis.yaml"
        self.conn_path = self.root / "config/connections.yaml"
        self.map_path = self.root / "config/mappings.yaml"
        self.reload()

    def reload(self):
        self.catalog = {k["id"]: k for k in load_yaml(self.catalog_path, {"kpis": []})["kpis"]}
        self.connections = load_yaml(self.conn_path, {}) or {}
        self.mappings = load_yaml(self.map_path, {}) or {}
        self._cache = {}

    def connector(self, name):
        if name not in self._cache:
            cfg = dict(self.connections[name])
            if cfg.get("kind") in ("file", "manual") and cfg.get("path") and not Path(cfg["path"]).is_absolute():
                cfg["path"] = str(self.root / cfg["path"])
            if cfg.get("kind") == "sql" and cfg["url"].startswith("sqlite:///") and not cfg["url"].startswith("sqlite:////"):
                cfg["url"] = "sqlite:///" + str(self.root / cfg["url"][len("sqlite:///"):])
            self._cache[name] = make_connector(name, cfg)
        return self._cache[name]

    def save_connections(self): save_yaml(self.conn_path, self.connections); self._cache = {}
    def save_mappings(self): save_yaml(self.map_path, self.mappings)

    # ---- ek KPI, ek period ------------------------------------------------------
    @staticmethod
    def _scalar(df):
        if df is None or df.empty: return None
        v = df.iloc[0, 0]
        return None if pd.isna(v) else float(v)

    def compute(self, kpi_id, start: date, end: date, period_label=None):
        k, m = self.catalog[kpi_id], self.mappings.get(kpi_id)
        res = dict(kpi_id=kpi_id, period=period_label or start.strftime("%Y-%m"), numerator=None, denominator=None, value=None, status="not_mapped", error=None)
        if not m: return res
        try:
            src = self.connector(m["source"])
            if isinstance(src, ManualConnector):
                row = src.value(kpi_id, res["period"])
                if row is None: res["status"] = "no_data"; return res
                n = row["numerator"]; d = row["denominator"]
                n = None if pd.isna(n) else float(n); d = None if pd.isna(d) else float(d)
            else:
                p = {"start": start.isoformat(), "end": end.isoformat()}
                n = self._scalar(src.query(m["numerator"], p))
                d = self._scalar(src.query(m["denominator"], p)) if m.get("denominator") else None
            res.update(numerator=n, denominator=d)
            mult = m.get("multiplier", k.get("multiplier") or 1)
            if n is None: res["status"] = "no_data"
            elif m.get("denominator") or d is not None:
                if not d: res["status"] = "no_data"
                else: res.update(value=n / d * mult, status="ok")
            else: res.update(value=n, status="ok")
        except Exception as e:
            res.update(status="error", error=str(e)[:300])
        return res

    def compute_range(self, kpi_ids, start: date, end: date):
        rows, cur = [], date(start.year, start.month, 1)
        while cur <= end:
            last = date(cur.year, cur.month, calendar.monthrange(cur.year, cur.month)[1])
            for kid in kpi_ids: rows.append(self.compute(kid, max(cur, start), min(last, end), cur.strftime("%Y-%m")))
            cur = date(cur.year + (cur.month == 12), cur.month % 12 + 1, 1)
        df = pd.DataFrame(rows)
        if df.empty: return df
        df["name"] = df.kpi_id.map(lambda i: self.catalog[i]["name"])
        df["unit"] = df.kpi_id.map(lambda i: self.catalog[i]["unit"])
        df["department"] = df.kpi_id.map(lambda i: self.catalog[i]["department"])
        df["edition"] = df.kpi_id.map(lambda i: self.catalog[i]["edition"])
        df["target"] = df.kpi_id.map(lambda i: (self.mappings.get(i) or {}).get("target"))
        return df
