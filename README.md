# UniKPI – Universal KPI Connector (NABH)

Kisi bhi source (hospital HIMS database, SQL Server, MySQL, PostgreSQL, Oracle, Excel, CSV, website/API, manual audit entry)
ko jodkar NABH KPI reports aur dashboards banane ka tool. 61 NABH KPIs (1st Ed Digital Health Standards + 6th Ed Hospital + Department Specific)
aapki Excel file se catalog mein pehle se load hain.

## Chalane ka tarika (Windows)
1. Python 3.10+ install karein.
2. `run.bat` par double-click karein  (pehli baar packages install hote hain, phir browser mein app khulta hai).
   Mac/Linux: `pip install -r requirements.txt && streamlit run app.py`

Demo data ke saath app turant 13 KPI cards dikhata hai (SQLite + CSV + Excel + manual entry se).

## Kaise kaam karta hai
```
Source (SQL/CSV/Excel/API/Manual) --connector--> SQL query (numerator, denominator)
        --> engine: value = numerator / denominator x multiplier (har mahine) --> dashboard + Excel report
```
* **Connections** page: source jodiye (SQL Server ke liye host/db/user/password; Excel/CSV ke liye path; API ke liye URL).
* **KPI Mapping** page: KPI chuniye, source chuniye, numerator/denominator SQL likhiye. `:start` / `:end` automatically har mahine ki dates se bharte hain. "Test" se turant result dekhein, phir Save.
* **Manual Entry**: jo KPI system mein nahi (audit, mock drill, hand hygiene observation) unki monthly values.
* **Dashboard**: cards (pichhle mahine se change, target), trend charts, table, Excel download.
* Excel/CSV mein SQL chalane ke liye DuckDB use hota hai: table ka naam = file ka naam (ya sheet ka naam), column naam lowercase + underscore.

## SQL Server connect karna
* `pip install pyodbc` + Microsoft "ODBC Driver 17/18 for SQL Server" install karein.
* Connections page > SQL Server. Windows login ke liye user/password khali chhodein.
* Password config file mein na likhein: `url: mssql+pyodbc://user:${DB_PASSWORD}@SERVER/DB?driver=...` aur DB_PASSWORD environment variable set karein.
* Suggestion: hospital DB par **read-only user** banayein.

## Files
```
app.py                 Streamlit UI
unikpi/connectors.py   SQL / file / API / manual connectors  (naya source = ek chhoti class)
unikpi/engine.py       KPI compute engine
catalog/nabh_kpis.yaml 61 KPI definitions   (tools/build_catalog.py se Excel se dobara ban sakta hai)
config/connections.yaml, config/mappings.yaml   aapki settings
demo/make_demo_data.py demo data generator
```
## Dhyan dein
* KPI ki query aapke HIMS ke table/column par depend karti hai – har hospital ka schema alag hota hai, isliye mapping ek baar karni padti hai. Demo mappings `config/mappings.yaml` mein example ke taur par hain.
* Catalog ke kuch KPIs mein denominator Excel se auto-detect nahi hua (jaise HOS-03, HOS-04); Mapping page par denominator khud likh sakte hain.
* NABH ke kuch KPIs sampling/audit se aate hain; unke liye Manual Entry use karein.
