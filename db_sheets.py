import streamlit as st
import gspread
from google.oauth2.service_account import Credentials
import bcrypt

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

@st.cache_resource
def get_spreadsheet():
    creds_dict = dict(st.secrets["gcp_service_account"])
    creds = Credentials.from_service_account_info(creds_dict, scopes=SCOPES)
    client = gspread.authorize(creds)
    sheet_url = st.secrets["connections"]["gsheets"]["spreadsheet"]
    return client.open_by_url(sheet_url)

def read_tab(tab_name: str):
    sh = get_spreadsheet()
    ws = sh.worksheet(tab_name)
    return ws.get_all_records()

def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def verify_password(plain: str, hashed: str) -> bool:
    if not plain or not hashed:
        return False
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))

def register_with_code(name: str, email: str, password: str, code: str):
    sh = get_spreadsheet()
    codes_ws = sh.worksheet("invite_codes")
    users_ws = sh.worksheet("users")

    codes_rows = codes_ws.get_all_records()
    target_row = None
    for idx, row in enumerate(codes_rows, start=2):
        used_val = str(row.get("used", "")).strip().upper()
        if str(row.get("code", "")).strip() == code.strip() and used_val != "TRUE":
            target_row = (idx, row)
            break

    if not target_row:
        return False, "رمز الدعوة غير صحيح أو مستخدم مسبقاً."

    row_idx, code_data = target_row
    email_clean = email.strip().lower()

    existing_users = users_ws.get_all_records()
    if any(str(u.get("email", "")).strip().lower() == email_clean for u in existing_users):
        return False, "هذا البريد مسجل مسبقاً."

    role = str(code_data.get("role", "student")).strip()
    users_ws.append_row([name.strip(), email_clean, hash_password(password), role])
    codes_ws.update_cell(row_idx, 4, "TRUE")
    return True, f"تم إنشاء الحساب بنجاح ({role})."

def login_user(email: str, password: str):
    users = read_tab("users")
    email_clean = email.strip().lower()
    for u in users:
        if str(u.get("email", "")).strip().lower() == email_clean:
            if verify_password(password, str(u.get("password_hash", ""))):
                return u
    return None