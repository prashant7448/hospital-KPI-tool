"""Login + roles. Passwords kabhi plain text mein store nahi hote (PBKDF2-SHA256 hash).
Users ka source: (1) Streamlit Cloud 'Secrets' [users.<naam>]  ya  (2) config/users.yaml (local PC).
Koi user configure na ho to app khuli rehti hai (sirf local use ke liye)."""
import base64, hashlib, hmac, os, time
import streamlit as st
from .engine import ROOT, load_yaml

ITER = 200_000
ROLE_PAGES = {
    "admin":  ["Dashboard", "Connections", "KPI Mapping", "Manual Entry", "KPI Catalog"],
    "editor": ["Dashboard", "KPI Mapping", "Manual Entry", "KPI Catalog"],
    "viewer": ["Dashboard"],
}

def hash_password(pw: str, salt: bytes | None = None) -> str:
    salt = salt or os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, ITER)
    return f"pbkdf2${ITER}${base64.b64encode(salt).decode()}${base64.b64encode(dk).decode()}"

def verify_password(pw: str, stored: str) -> bool:
    try:
        _, it, salt, dk = stored.split("$")
        new = hashlib.pbkdf2_hmac("sha256", pw.encode(), base64.b64decode(salt), int(it))
        return hmac.compare_digest(new, base64.b64decode(dk))
    except Exception:
        return False

def load_users() -> dict:
    try:
        if "users" in st.secrets:
            return {k: {kk: (list(vv) if isinstance(vv, (list, tuple)) else vv) for kk, vv in dict(v).items()} for k, v in st.secrets["users"].items()}
    except Exception:
        pass
    return (load_yaml(ROOT / "config/users.yaml", {}) or {}).get("users", {}) or {}

def require_login():
    """Login ho gaya to user dict lautata hai; login zaroori nahi (koi user nahi) to None; warna form dikhakar ruk jata hai."""
    users = load_users()
    if not users:
        return None
    name = st.session_state.get("auth_user")
    if name in users:
        u = dict(users[name]); u["username"] = name; u.setdefault("role", "viewer")
        return u
    st.title("📊 UniKPI")
    st.subheader("Login")
    with st.form("login"):
        un = st.text_input("Username")
        pw = st.text_input("Password", type="password")
        ok = st.form_submit_button("Login")
    if ok:
        u = users.get(un.strip())
        if u and verify_password(pw, u.get("password_hash", "")):
            st.session_state["auth_user"] = un.strip(); st.rerun()
        time.sleep(1.5)
        st.error("Username ya password galat hai.")
    st.stop()

def allowed_pages(user) -> list:
    return list(ROLE_PAGES["admin"]) if user is None else ROLE_PAGES.get(user.get("role", "viewer"), ["Dashboard"])

def dept_ok(user, dept: str) -> bool:
    return user is None or not user.get("departments") or dept in user["departments"]
