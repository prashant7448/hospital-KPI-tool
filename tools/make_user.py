"""Naya user banane ka tool.  Chalane ka tarika (UniKPI folder mein):
    .venv\Scripts\python tools\make_user.py        (Windows)
Ye password ka hash banakar do format deta hai:
  1) Streamlit Cloud ke 'Secrets' ke liye (TOML)   2) apne PC ki config/users.yaml ke liye (YAML)"""
import sys, getpass
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from unikpi.auth import hash_password, ROLE_PAGES

print("Roles:", ", ".join(ROLE_PAGES), "  (admin = sab, editor = mapping+manual, viewer = sirf dashboard)")
user = input("Username (chhote akshar, bina space): ").strip().lower()
name = input("Poora naam: ").strip() or user
role = input("Role [viewer]: ").strip().lower() or "viewer"
assert role in ROLE_PAGES, "role galat hai"
deps = [d.strip() for d in input("Sirf in departments ke KPIs dikhane hain? (comma se, jaise Cardiology,Hospital; sab ke liye khali chhodein): ").split(",") if d.strip()]
pw = getpass.getpass("Password (kam se kam 8 akshar): ")
assert len(pw) >= 8, "password chhota hai"
assert pw == getpass.getpass("Password dobara: "), "dono password alag hain"
h = hash_password(pw)
dl = "[" + ", ".join(f'"{d}"' for d in deps) + "]"
print("\n=== Streamlit Cloud Secrets (App settings > Secrets mein paste karein) ===")
print(f'[users.{user}]\nname = "{name}"\nrole = "{role}"\npassword_hash = "{h}"' + (f"\ndepartments = {dl}" if deps else ""))
print("\n=== PC ke liye config/users.yaml (users: ke neeche) ===")
print(f'  {user}:\n    name: "{name}"\n    role: {role}\n    password_hash: "{h}"' + (f"\n    departments: {deps}" if deps else ""))
