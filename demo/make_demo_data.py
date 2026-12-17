"""Demo data banata hai taaki tool bina real hospital DB ke bhi test ho sake.
Ek SQLite (HIMS jaisa), ek CSV (hand-hygiene audit), ek Excel (IT tickets), aur manual entries."""
import sqlite3, random, pandas as pd
from pathlib import Path
random.seed(7)
root = Path(__file__).resolve().parent.parent
data = root / "data"; data.mkdir(exist_ok=True)
db = data / "hospital.db"; db.unlink(missing_ok=True)
c = sqlite3.connect(db)
c.executescript("""
CREATE TABLE opd_visits(visit_id INTEGER PRIMARY KEY, visit_date TEXT, booking_mode TEXT, digital_rx INTEGER, feedback_digital INTEGER);
CREATE TABLE abha_accounts(abha_id INTEGER PRIMARY KEY, created_date TEXT);
CREATE TABLE ipd_discharges(adm_id INTEGER PRIMARY KEY, discharge_date TEXT, digital_bill INTEGER, digital_summary INTEGER, feedback_digital INTEGER, inpatient_days INTEGER, discharge_minutes INTEGER);
CREATE TABLE incidents(inc_id INTEGER PRIMARY KEY, inc_date TEXT, inc_type TEXT);
""")
months = [(2026, m) for m in range(7, 13)]
for i, (y, m) in enumerate(months):
    imp = i * 0.04          # digital adoption har mahine badh raha hai
    for _ in range(random.randint(900, 1100)):
        d = f"{y}-{m:02d}-{random.randint(1, 28):02d}"
        c.execute("INSERT INTO opd_visits(visit_date,booking_mode,digital_rx,feedback_digital) VALUES(?,?,?,?)",
                  (d, "DIGITAL" if random.random() < .35 + imp else "WALKIN", int(random.random() < .6 + imp), int(random.random() < .25 + imp)))
    for _ in range(random.randint(80, 140)):
        c.execute("INSERT INTO abha_accounts(created_date) VALUES(?)", (f"{y}-{m:02d}-{random.randint(1, 28):02d}",))
    for _ in range(random.randint(180, 240)):
        c.execute("INSERT INTO ipd_discharges(discharge_date,digital_bill,digital_summary,feedback_digital,inpatient_days,discharge_minutes) VALUES(?,?,?,?,?,?)",
                  (f"{y}-{m:02d}-{random.randint(1, 28):02d}", int(random.random() < .9 + imp / 4), int(random.random() < .7 + imp), int(random.random() < .3 + imp), random.randint(1, 9), random.randint(60, 240)))
    for _ in range(random.randint(3, 9)):
        c.execute("INSERT INTO incidents(inc_date,inc_type) VALUES(?,?)", (f"{y}-{m:02d}-{random.randint(1, 28):02d}", "FALL"))
    for _ in range(random.randint(10, 20)):
        c.execute("INSERT INTO incidents(inc_date,inc_type) VALUES(?,?)", (f"{y}-{m:02d}-{random.randint(1, 28):02d}", random.choice(["NEAR_MISS"] * 3 + ["NEEDLESTICK"])))
c.commit(); c.close()

rows = []
for y, m in months:
    for d in (5, 12, 19, 26):
        opp = random.randint(80, 120); rows.append(dict(audit_date=f"{y}-{m:02d}-{d:02d}", ward=random.choice(["ICU", "Ward A", "Ward B"]), opportunities=opp, actions_performed=int(opp * random.uniform(.78, .95))))
pd.DataFrame(rows).to_csv(data / "hand_hygiene_audit.csv", index=False)

rows = []
for y, m in months:
    for _ in range(random.randint(60, 90)):
        rows.append(dict(ticket_date=f"{y}-{m:02d}-{random.randint(1, 28):02d}", category=random.choice(["HIMS", "Network", "Printer"]), within_sla=int(random.random() < .88)))
pd.DataFrame(rows).to_excel(data / "it_tickets.xlsx", index=False, sheet_name="tickets")

man = [dict(kpi_id="HOS-04", period=f"{y}-{m:02d}", numerator=random.randint(2, 7), denominator=random.randint(140, 180), remarks="Monthly audit") for y, m in months]
pd.DataFrame(man).to_csv(data / "manual_entries.csv", index=False)
print("demo data ready ->", data)
