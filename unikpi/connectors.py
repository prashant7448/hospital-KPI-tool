"""Universal connectors: har source ek hi interface deta hai -> query(sql, params) -> DataFrame.

Supported kinds
  sql      : SQL Server, MySQL/MariaDB, PostgreSQL, Oracle, SQLite  (SQLAlchemy URL)
  file     : CSV / Excel (.xlsx/.xls) file ya poora folder  (DuckDB se SQL chalta hai)
  api      : Website / REST API jo JSON deta hai  (data DuckDB table "data" ban jata hai)
  manual   : Audit/manual entry (data/manual_entries.csv)
SQL mein named parameters :start aur :end use karein (date range ke liye)."""
from __future__ import annotations
import os, re, glob
from pathlib import Path
import pandas as pd

def _expand_env(s):
    return re.sub(r"\$\{(\w+)\}", lambda m: os.environ.get(m.group(1), ""), s) if isinstance(s, str) else s

# ---- helper: connection URL banane ke liye (UI mein use hota hai) -----------------
def build_sql_url(kind: str, host="", port="", database="", user="", password="", driver="ODBC Driver 17 for SQL Server"):
    from urllib.parse import quote_plus
    pw = quote_plus(password or "")
    if kind == "sqlite":
        return f"sqlite:///{database}"
    if kind == "sqlserver":
        d = quote_plus(driver)
        auth = f"{user}:{pw}@" if user else ""
        extra = f"driver={d}" + ("" if user else "&trusted_connection=yes") + "&TrustServerCertificate=yes"
        return f"mssql+pyodbc://{auth}{host}{':'+str(port) if port else ''}/{database}?{extra}"
    if kind == "mysql":
        return f"mysql+pymysql://{user}:{pw}@{host}:{port or 3306}/{database}"
    if kind == "postgres":
        return f"postgresql+psycopg2://{user}:{pw}@{host}:{port or 5432}/{database}"
    if kind == "oracle":
        return f"oracle+oracledb://{user}:{pw}@{host}:{port or 1521}/?service_name={database}"
    raise ValueError(kind)

class Connector:
    kind = "base"
    def __init__(self, name, **cfg): self.name, self.cfg = name, cfg
    def query(self, sql: str, params: dict | None = None) -> pd.DataFrame: raise NotImplementedError
    def tables(self) -> list[str]: return []
    def columns(self, table: str) -> list[str]:
        try: return list(self.query(f"SELECT * FROM {table} LIMIT 0").columns)
        except Exception: return []
    def test(self) -> tuple[bool, str]:
        try: return True, f"OK - {len(self.tables())} tables/sheets mile"
        except Exception as e: return False, str(e)

class SQLConnector(Connector):
    kind = "sql"
    _engine = None
    def engine(self):
        if self._engine is None:
            from sqlalchemy import create_engine
            self._engine = create_engine(_expand_env(self.cfg["url"]), pool_pre_ping=True)
        return self._engine
    def query(self, sql, params=None):
        from sqlalchemy import text
        with self.engine().connect() as c:
            return pd.read_sql(text(sql), c, params=params or {})
    def tables(self):
        from sqlalchemy import inspect
        i = inspect(self.engine()); out = list(i.get_table_names()) + list(i.get_view_names()); return sorted(out)
    def columns(self, table):
        from sqlalchemy import inspect
        return [c["name"] for c in inspect(self.engine()).get_columns(table)]

class _DuckConnector(Connector):
    """Files/API: data memory mein load karke DuckDB par SQL chalate hain."""
    _con = None
    def _load(self, con): raise NotImplementedError
    def con(self):
        if self._con is None:
            import duckdb
            self._con = duckdb.connect(":memory:"); self._load(self._con)
        return self._con
    def refresh(self): self._con = None
    def query(self, sql, params=None):
        sql = re.sub(r"(?<![:\w]):(\w+)", r"$\1", sql)           # :start -> $start
        names = set(re.findall(r"\$(\w+)", sql))
        p = {k: v for k, v in (params or {}).items() if k in names}
        return self.con().execute(sql, p).fetchdf()
    def tables(self): return [r[0] for r in self.con().execute("SHOW TABLES").fetchall()]

def _tname(s): return re.sub(r"\W+", "_", s).strip("_").lower() or "t"

class FileConnector(_DuckConnector):
    kind = "file"
    def _load(self, con):
        p = Path(_expand_env(self.cfg["path"]))
        files = [Path(f) for f in glob.glob(str(p / "*"))] if p.is_dir() else [p]
        for f in files:
            ext = f.suffix.lower()
            if ext in (".csv", ".txt", ".tsv"):
                df = pd.read_csv(f, sep=None, engine="python", encoding_errors="replace")
                self._reg(con, _tname(f.stem), df)
            elif ext in (".xlsx", ".xlsm", ".xls"):
                sheets = pd.read_excel(f, sheet_name=None)
                multi = len(sheets) > 1
                for sn, df in sheets.items():
                    self._reg(con, _tname(f"{f.stem}_{sn}" if multi else f.stem), df)
                    if multi: self._reg(con, _tname(sn), df)       # sheet naam se bhi milega
    @staticmethod
    def _reg(con, name, df):
        df = df.copy(); df.columns = [re.sub(r"\W+", "_", str(c)).strip("_").lower() for c in df.columns]
        for c in df.columns:                                       # date jaisi columns ko date bana do
            if pd.api.types.is_object_dtype(df[c]) or pd.api.types.is_string_dtype(df[c]):
                if df[c].dropna().astype(str).str.match(r"^\d{4}-\d{2}-\d{2}").all() and df[c].notna().any():
                    try: df[c] = pd.to_datetime(df[c])
                    except Exception: pass
        con.register("_tmp", df); con.execute(f'CREATE OR REPLACE TABLE "{name}" AS SELECT * FROM _tmp'); con.unregister("_tmp")

class APIConnector(_DuckConnector):
    kind = "api"
    def _load(self, con):
        import requests
        hdr = {k: _expand_env(v) for k, v in (self.cfg.get("headers") or {}).items()}
        r = requests.get(_expand_env(self.cfg["url"]), headers=hdr, timeout=60); r.raise_for_status()
        data = r.json()
        for key in filter(None, (self.cfg.get("json_path") or "").split(".")):
            data = data[key]
        df = pd.json_normalize(data)
        FileConnector._reg(con, "data", df)

class ManualConnector(Connector):
    kind = "manual"
    def path(self): return Path(self.cfg.get("path", "data/manual_entries.csv"))
    def load(self):
        p = self.path()
        if p.exists(): return pd.read_csv(p, dtype={"period": str})
        return pd.DataFrame(columns=["kpi_id", "period", "numerator", "denominator", "remarks"])
    def tables(self): return ["manual_entries"]
    def query(self, sql, params=None): return self.load()
    def save_entry(self, kpi_id, period, numerator, denominator=None, remarks=""):
        df = self.load(); df = df[~((df.kpi_id == kpi_id) & (df.period == period))]
        df = pd.concat([df, pd.DataFrame([dict(kpi_id=kpi_id, period=period, numerator=numerator, denominator=denominator, remarks=remarks)])])
        self.path().parent.mkdir(parents=True, exist_ok=True); df.to_csv(self.path(), index=False)
    def value(self, kpi_id, period):
        df = self.load(); r = df[(df.kpi_id == kpi_id) & (df.period == period)]
        return None if r.empty else r.iloc[-1]

REGISTRY = {"sql": SQLConnector, "file": FileConnector, "api": APIConnector, "manual": ManualConnector}

def make_connector(name: str, cfg: dict) -> Connector:
    cfg = dict(cfg); kind = cfg.pop("kind")
    return REGISTRY[kind](name, **cfg)
