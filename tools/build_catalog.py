"""NABH KPI Excel  ->  catalog/nabh_kpis.yaml
Usage: python tools/build_catalog.py catalog/NABH_KPI.xlsx catalog/nabh_kpis.yaml
Naya edition/sheet aaye to is script ko chala kar catalog dobara bana sakte hain."""
import re, sys, yaml, openpyxl

def clean(v):
    if v is None: return None
    s = re.sub(r"\s+", " ", str(v)).strip()
    return s or None

def mult_from(text, unit):
    m = re.search(r"[xX*]\s*(\d+)", text or "")
    if m: return int(m.group(1))
    return 100 if (unit or "").lower().replace(" ", "").startswith("percent") else 1

def parse_dhs(ws):
    out = []
    for r in ws.iter_rows(min_row=4, values_only=True):
        if not isinstance(r[0], (int, float)): continue
        formula = clean(r[5]) or ""
        unit = clean(r[6])
        f = re.sub(r"[{}]", "", formula)
        f = re.sub(r"\)?\s*\*\s*100\s*$", "", f).strip()
        f = f.strip("() ")
        if " / " in f:
            num, den = [x.strip("() ") for x in f.split(" / ", 1)]
        else:
            num, den = f, None
        out.append(dict(id=f"DHS-{int(r[0]):02d}", edition="1st Ed Digital Health Standards",
            department="Hospital", standard=clean(r[8]) and clean(r[8]).split(" ")[0:2] and " ".join(clean(r[8]).split(" ")[0:2]),
            name=clean(r[1]), definition=clean(r[2]), numerator_label=num, denominator_label=den,
            multiplier=mult_from(formula, unit), unit=unit, frequency=clean(r[7]),
            category=clean(r[9]), notes=clean(r[10])))
    return out

def parse_6th(ws, prefix, edition, first_row, num_col=4, mult_col=5, unit_col=6, dept_default="Hospital"):
    out, cur, dept = [], None, dept_default
    for r in ws.iter_rows(min_row=first_row, values_only=True):
        r = list(r) + [None] * 12
        sno = r[0]
        isnum = isinstance(sno, (int, float)) or (isinstance(sno, str) and sno.strip().isdigit())
        if isnum:
            if prefix == "HOS":   # hospital sheet: col B standard, C indicator, D definition
                std, name, defi = clean(r[1]), clean(r[2]), clean(r[3])
            else:
                std, name, defi = clean(r[1]), clean(r[2]), clean(r[3])
            unit = clean(r[unit_col])
            cur = dict(id=f"{prefix}-{int(float(sno)):02d}", edition=edition, department=dept,
                standard=std, name=name, definition=defi, numerator_label=clean(r[num_col]),
                denominator_label=None, multiplier=mult_from(clean(r[mult_col]), unit),
                unit=unit, frequency=clean(r[7]), category=None,
                notes=clean(r[8]), his_guide=clean(r[9]))
            out.append(cur)
        elif cur is not None and clean(r[num_col]) and not clean(r[0]):
            if cur["denominator_label"] is None:
                cur["denominator_label"] = clean(r[num_col])
        elif isinstance(sno, str) and clean(sno) and not any(clean(x) for x in r[1:6]):
            dept = clean(sno); cur = None
    return out

def main(src, dst):
    wb = openpyxl.load_workbook(src, data_only=True)
    kpis = parse_dhs(wb["1st Ed DHS"])
    kpis += parse_6th(wb["6th Ed Hospital"], "HOS", "6th Ed Hospital KPIs", 3)
    kpis += parse_6th(wb["6th Ed Department Specific"], "DEP", "6th Ed Department Specific KPIs", 3, dept_default="Department")
    for k in kpis:
        if k["denominator_label"] is None and k["multiplier"] != 1 and "ratio" not in (k["unit"] or "").lower():
            pass
    yaml.safe_dump({"kpis": kpis}, open(dst, "w", encoding="utf-8"), allow_unicode=True, sort_keys=False, width=120)
    print(f"{len(kpis)} KPIs -> {dst}")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
