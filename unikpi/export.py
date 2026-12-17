import io
import pandas as pd

def to_excel(df: pd.DataFrame) -> bytes:
    ok = df[df.status == "ok"]
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as xw:
        if not ok.empty:
            piv = ok.pivot_table(index=["kpi_id", "name", "unit"], columns="period", values="value", aggfunc="first").round(2).reset_index()
            piv.to_excel(xw, sheet_name="KPI Summary", index=False)
        cols = ["kpi_id", "name", "department", "period", "numerator", "denominator", "value", "unit", "target", "status", "error"]
        df[cols].to_excel(xw, sheet_name="Detail", index=False)
        for ws in xw.book.worksheets:
            for col in ws.columns:
                ws.column_dimensions[col[0].column_letter].width = min(60, max(10, max(len(str(c.value or "")) for c in col) + 2))
            ws.freeze_panes = "A2"
    return buf.getvalue()
