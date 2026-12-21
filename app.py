import base64
import hashlib
import html
import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path

import requests
import streamlit as st

st.set_page_config(
    page_title="منصتي التعليمية",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
STORE_FILE = BASE_DIR / "platform_data.json"
BACKUP_FILE = BASE_DIR / "platform_data.bak.json"

DEFAULT_CODES = {
    "TEACH-2026": "teacher",
    "STU-2026": "student",
}


def esc(val) -> str:
    return html.escape(str(val or ""))


def hash_pw(pw: str) -> str:
    return hashlib.sha256(pw.encode("utf-8")).hexdigest()


def _empty_store() -> dict:
    return {
        "invite_codes": DEFAULT_CODES.copy(),
        "users": [],
        "teachers": {},
        "students": [],
        "items": [],
    }


def _read_json_safe(path: Path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return data
    except Exception:
        return None
    return None


def _sb_config():
    url = str(st.secrets.get("SUPABASE_URL", "")).strip().rstrip("/")
    key = str(st.secrets.get("SUPABASE_KEY", "")).strip()
    if url and key:
        return url, key
    return None, None


def _sb_headers(key: str) -> dict:
    headers = {
        "apikey": key,
        "Content-Type": "application/json",
    }
    if not key.startswith("sb_secret_"):
        headers["Authorization"] = f"Bearer {key}"
    return headers


def _normalize_store(data: dict) -> dict:
    data.setdefault("invite_codes", DEFAULT_CODES.copy())
    data.setdefault("users", [])
    data.setdefault("teachers", {})
    data.setdefault("students", [])
    data.setdefault("items", [])
    for s in data["students"]:
        s.setdefault("courses", [])
    for it in data["items"]:
        it.setdefault("target_mode", "all")
        it.setdefault("target_emails", [])
        it.setdefault("attachment_name", "")
        it.setdefault("attachment_b64", "")
        it.setdefault("notes", "")
    return data


def _write_local_store(normalized: dict) -> None:
    payload = json.dumps(normalized, ensure_ascii=False, indent=2)
    tmp_file = BASE_DIR / "platform_data.json.tmp"
    tmp_file.write_text(payload, encoding="utf-8")
    os.replace(tmp_file, STORE_FILE)
    try:
        BACKUP_FILE.write_text(payload, encoding="utf-8")
    except Exception:
        pass


def load_store() -> dict:
    url, key = _sb_config()
    if url and key:
        try:
            res = requests.get(
                f"{url}/rest/v1/platform_store?id=eq.main&select=payload",
                headers=_sb_headers(key),
                timeout=12,
            )
            res.raise_for_status()
            rows = res.json()
            if rows and isinstance(rows[0].get("payload"), dict):
                return _normalize_store(rows[0]["payload"])
        except Exception:
            pass

    data = _read_json_safe(STORE_FILE)
    if data is None:
        data = _read_json_safe(BACKUP_FILE) or _empty_store()
        normalized = _normalize_store(data)
        _write_local_store(normalized)
        return normalized
    return _normalize_store(data)


def save_store(data: dict) -> None:
    normalized = _normalize_store(data)
    _write_local_store(normalized)

    url, key = _sb_config()
    if url and key:
        headers = _sb_headers(key)
        headers["Prefer"] = "return=minimal"
        try:
            res = requests.patch(
                f"{url}/rest/v1/platform_store?id=eq.main",
                headers=headers,
                json={
                    "payload": normalized,
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                },
                timeout=12,
            )
            res.raise_for_status()
        except Exception:
            pass


HERO_SVG = """
<svg width="110" height="74" viewBox="0 0 110 74" fill="none" xmlns="http://www.w3.org/2000/svg">
  <circle cx="84" cy="22" r="16" fill="#FDE047" fill-opacity="0.9"/>
  <path d="M18 54L56 36L94 54L56 68L18 54Z" fill="#FFFFFF" fill-opacity="0.95"/>
  <path d="M34 60V70C34 72 78 72 78 70V60" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round"/>
  <circle cx="24" cy="20" r="5" fill="#F9A8D4"/>
  <path d="M98 52L103 57M103 52L98 57" stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="round"/>
</svg>
"""


def apply_theme(mode: str):
    sidebar_bg = (
        "linear-gradient(180deg, #5B21B6 0%, #7E22CE 52%, #DB2777 100%)"
        if mode == "teacher"
        else "#FFFFFF"
    )
    sidebar_text = "#FFFFFF" if mode == "teacher" else "#1E1B4B"
    sidebar_border = "none" if mode == "teacher" else "1px solid #E2E8F0"

    st.markdown(
        f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@600;700;800&family=IBM+Plex+Sans+Arabic:wght@500;600;700&display=swap');

    :root {{
        color-scheme: light !important;
    }}

    [data-testid="stHeaderActionElements"], .stMarkdown a[href^="#"], #MainMenu, footer {{
        display: none !important;
    }}

    [data-testid="stIconMaterial"],
    [data-testid="stExpanderToggleIcon"],
    [data-testid="stSidebarCollapseButton"] span,
    span[data-testid="stIconMaterial"],
    [class*="material-symbols"],
    [class*="material-icons"] {{
        font-family: 'Material Symbols Rounded', 'Material Icons' !important;
        font-variation-settings: normal !important;
        letter-spacing: normal !important;
        overflow: hidden !important;
        max-width: 1.5rem !important;
    }}

    .stApp p, .stApp label, .stApp div, .stApp button, .stApp input, .stApp textarea {{
        font-family: 'IBM Plex Sans Arabic', 'Cairo', sans-serif !important;
    }}

    .stApp {{
        background:
            radial-gradient(circle at 8% 10%, #EDE9FE 0%, transparent 38%),
            radial-gradient(circle at 92% 14%, #FCE7F3 0%, transparent 38%),
            radial-gradient(circle at 50% 95%, #FEF3C7 0%, transparent 42%),
            #FAF8FF !important;
        color: #1E1B4B !important;
    }}

    .block-container {{
        direction: rtl;
        text-align: right;
        max-width: 1240px;
        padding: 1.25rem 1.25rem 6rem 1.25rem !important;
    }}

    button[data-baseweb="tab"] {{
        color: #6B7280 !important;
        font-weight: 700 !important;
    }}
    button[data-baseweb="tab"][aria-selected="true"] {{
        color: #4C1D95 !important;
    }}

    [data-testid="stForm"], .surface-fun, .stat-fun {{
        background: #FFFFFF !important;
        color: #1E1B4B !important;
    }}

    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] label,
    .stTextInput label,
    .stTextArea label,
    .stSelectbox label,
    .stMultiSelect label {{
        color: #312E81 !important;
        font-weight: 700 !important;
    }}

    .stTextInput input,
    .stTextArea textarea,
    [data-baseweb="input"] input,
    [data-baseweb="base-input"] {{
        background-color: #F8FAFC !important;
        color: #0F172A !important;
        -webkit-text-fill-color: #0F172A !important;
        border-color: #CBD5E1 !important;
        caret-color: #5B21B6 !important;
    }}

    .stTextInput input::placeholder,
    .stTextArea textarea::placeholder {{
        color: #94A3B8 !important;
        -webkit-text-fill-color: #94A3B8 !important;
    }}

    [data-testid="stTextInput"] button {{
        font-family: 'Material Symbols Rounded', 'Material Icons' !important;
        color: #475569 !important;
        background: transparent !important;
    }}

    .stButton > button[kind="primary"],
    [data-testid="stBaseButton-primary"] {{
        background: linear-gradient(90deg, #6D28D9 0%, #DB2777 100%) !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        border: none !important;
        font-weight: 800 !important;
    }}

    [data-testid="stSidebar"] {{
        direction: rtl;
        text-align: right;
        background: {sidebar_bg} !important;
        border-left: {sidebar_border} !important;
    }}
    [data-testid="stSidebar"] .stMarkdown,
    [data-testid="stSidebar"] .stRadio label,
    [data-testid="stSidebar"] .stExpander summary {{
        color: {sidebar_text} !important;
    }}

    [data-testid="stSidebar"] .stButton > button {{
        background: {"#FFFFFF" if mode == "teacher" else "#F1F5F9"} !important;
        color: {"#5B21B6" if mode == "teacher" else "#1E1B4B"} !important;
        border: none !important;
        border-radius: 14px !important;
        font-weight: 800 !important;
        padding: 10px 16px !important;
    }}

    [data-testid="stSidebar"] .stExpander {{
        background: {"rgba(255,255,255,0.14)" if mode == "teacher" else "#F8FAFC"} !important;
        border-radius: 16px !important;
        border: 1px solid {"rgba(255,255,255,0.22)" if mode == "teacher" else "#E2E8F0"} !important;
    }}

    [data-testid="stSidebar"] [data-testid="stExpander"] summary {{
        display: flex !important;
        align-items: center !important;
        justify-content: space-between !important;
        gap: 8px !important;
        white-space: nowrap !important;
        overflow: hidden !important;
        text-overflow: ellipsis !important;
    }}

    [data-testid="stSidebar"] [data-testid="stExpander"] summary p {{
        margin: 0 !important;
        overflow: hidden !important;
        text-overflow: ellipsis !important;
    }}

    .hero-play {{
        background: linear-gradient(125deg, #6D28D9 0%, #DB2777 55%, #F59E0B 100%);
        color: #FFFFFF;
        border-radius: 26px;
        padding: 22px 24px;
        margin-bottom: 20px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
        box-shadow: 0 16px 34px rgba(109, 40, 217, 0.18);
    }}
    .hero-play h2, .hero-play p {{ color: #FFFFFF !important; -webkit-text-fill-color: #FFFFFF !important; margin: 0; }}
    .hero-play h2 {{ font-size: 1.75rem; font-weight: 800; }}
    .hero-play p {{ margin-top: 6px; font-weight: 600; opacity: 0.96; }}

    .stat-fun {{
        border: 2px solid #F3E8FF;
        border-radius: 22px;
        padding: 18px 22px;
        box-shadow: 0 8px 20px rgba(124, 58, 237, 0.06);
    }}
    .stat-fun .lbl {{ color: #6B7280 !important; font-weight: 700; font-size: 0.94rem; }}
    .stat-fun .num {{ color: #4C1D95 !important; font-weight: 800; font-size: 2.05rem; line-height: 1.15; margin-top: 4px; }}

    .surface-fun {{
        border: 2px solid #F3E8FF;
        border-radius: 22px;
        padding: 20px 22px;
        margin-bottom: 16px;
    }}

    .course-fun {{
        border-radius: 22px;
        padding: 20px;
        height: 100%;
        border: 2px solid rgba(255,255,255,0.8);
        box-shadow: 0 8px 20px rgba(15, 23, 42, 0.05);
    }}
    .cf-1 {{ background: linear-gradient(145deg, #EDE9FE, #DDD6FE); }}
    .cf-2 {{ background: linear-gradient(145deg, #FCE7F3, #FBCFE8); }}
    .cf-3 {{ background: linear-gradient(145deg, #FEF3C7, #FDE68A); }}

    .bar-track {{ height: 10px; background: rgba(255,255,255,0.85); border-radius: 999px; overflow: hidden; margin-top: 10px; }}
    .bar-fill {{ height: 100%; border-radius: 999px; }}

    .pill-fun {{
        background: #FEF3C7;
        color: #92400E !important;
        padding: 5px 12px;
        border-radius: 999px;
        font-size: 0.84rem;
        font-weight: 800;
        white-space: nowrap;
    }}
    .clean-table {{ width: 100%; border-collapse: collapse; }}
    .clean-table th {{ background: #FAF5FF; color: #4C1D95 !important; text-align: right; padding: 12px 14px; font-weight: 800; border-bottom: 2px solid #F3E8FF; }}
    .clean-table td {{ padding: 12px 14px; font-weight: 600; color: #1E1B4B !important; border-bottom: 1px solid #F5F3FF; }}

    @media (max-width: 768px) {{
        [data-testid="stSidebar"] {{
            min-width: 260px !important;
            max-width: 82vw !important;
        }}
        .block-container {{
            padding: 1rem 0.9rem 6rem 0.9rem !important;
        }}
        .hero-play {{
            flex-direction: column;
            align-items: flex-start;
            padding: 18px 18px;
        }}
        .hero-play svg {{
            width: 84px;
            height: 56px;
            align-self: flex-end;
        }}
    }}
    </style>
    """,
        unsafe_allow_html=True,
    )


def _normalize_url(text: str) -> str:
    val = (text or "").strip()
    if val.startswith("www."):
        return "https://" + val
    return val


def _item_visible_to_student(item: dict, student_email: str) -> bool:
    if item.get("target_mode") == "selected":
        return student_email in (item.get("target_emails") or [])
    return True


def _render_attachment_controls(item: dict, key_prefix: str):
    notes = _normalize_url(item.get("notes") or "")
    if notes:
        if notes.startswith(("http://", "https://")):
            safe_href = esc(notes)
            st.markdown(
                f"<div style='margin:6px 0 10px 0;'><a href='{safe_href}' target='_blank' rel='noopener noreferrer' "
                f"style='display:inline-block;background:#EDE9FE;color:#4C1D95;font-weight:800;"
                f"padding:8px 14px;border-radius:12px;text-decoration:none;'>🔗 فتح الرابط المرفق</a></div>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(f"📝 {esc(notes)}")

    b64 = item.get("attachment_b64") or ""
    fname = item.get("attachment_name") or "attachment"
    if b64:
        try:
            raw = base64.b64decode(b64)
            st.download_button(
                label=f"⬇️ تحميل المرفق: {fname}",
                data=raw,
                file_name=fname,
                key=f"dl_{key_prefix}_{item['id']}",
            )
        except Exception:
            st.warning("تعذر فك ترميز المرفق.")


store = load_store()
user = st.session_state.get("user")

if not user:
    apply_theme("student")
    _, box, _ = st.columns([1, 1.35, 1])
    with box:
        st.markdown(
            f"<div class='hero-play'><div><h2>منصتي التعليمية ✨</h2><p>تعلّم بمرح وتنظيم للمعلمين والطلاب</p></div>{HERO_SVG}</div>",
            unsafe_allow_html=True,
        )
        t_in, t_up = st.tabs(["تسجيل الدخول", "حساب جديد"])
        with t_in:
            with st.form("login_form"):
                ident = st.text_input("البريد الإلكتروني").strip().lower()
                pw = st.text_input("كلمة المرور", type="password")
                if st.form_submit_button("دخول", type="primary", use_container_width=True):
                    found = next(
                        (u for u in store["users"] if u["email"] == ident and u["password_hash"] == hash_pw(pw)),
                        None,
                    )
                    if found:
                        st.session_state["user"] = {
                            "name": found["name"],
                            "email": found["email"],
                            "role": found["role"],
                        }
                        st.rerun()
                    else:
                        st.error("بيانات الدخول غير صحيحة.")
        with t_up:
            with st.form("signup_form"):
                name = st.text_input("الاسم الكامل").strip()
                email = st.text_input("البريد الإلكتروني").strip().lower()
                code = st.text_input("رمز الدعوة", type="password").strip()
                pw = st.text_input("كلمة المرور", type="password")
                if st.form_submit_button("إنشاء الحساب", type="primary", use_container_width=True):
                    role = store["invite_codes"].get(code)
                    if not name or "@" not in email or not pw:
                        st.error("أكملي جميع الحقول.")
                    elif not role:
                        st.error("رمز الدعوة غير صحيح.")
                    elif any(u["email"] == email for u in store["users"]):
                        st.error("هذا البريد مسجل مسبقاً.")
                    else:
                        store["users"].append(
                            {"name": name, "email": email, "password_hash": hash_pw(pw), "role": role}
                        )
                        uname = email.split("@")[0]
                        if role == "teacher":
                            store["teachers"][uname] = {
                                "name": name,
                                "email": email,
                                "courses": ["لغتي", "رياضيات", "إنجليزي"],
                            }
                        else:
                            store["students"].append(
                                {
                                    "id": uuid.uuid4().hex[:6],
                                    "name": name,
                                    "email": email,
                                    "class": "الصف الأول",
                                    "courses": [],
                                }
                            )
                        save_store(store)
                        st.session_state["user"] = {"name": name, "email": email, "role": role}
                        st.rerun()

elif user.get("role") == "teacher":
    apply_theme("teacher")
    uname = user["email"].split("@")[0]
    teacher = store["teachers"].setdefault(
        uname,
        {"name": user["name"], "email": user["email"], "courses": ["لغتي", "رياضيات", "إنجليزي"]},
    )
    students = store["students"]
    items = store["items"]

    with st.sidebar:
        st.markdown(
            f"<div style='padding:6px 4px 14px 4px;'><div style='font-size:1.4rem;font-weight:800;'>🎨 {esc(teacher['name'])}</div><div style='opacity:0.92;font-size:0.95rem;'>ركن المعلم</div></div>",
            unsafe_allow_html=True,
        )
        nav = st.radio("التنقل", ["نظرة عامة", "الطلاب", "المقررات والمحتوى"], label_visibility="collapsed")
        st.markdown("---")
        with st.expander("➕ إضافة مقرر"):
            nc = st.text_input("اسم المقرر")
            if st.button("حفظ المقرر", use_container_width=True) and nc.strip():
                if nc.strip() not in teacher["courses"]:
                    teacher["courses"].append(nc.strip())
                    save_store(store)
                    st.rerun()
        st.markdown("---")
        if st.button("تسجيل الخروج", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    st.markdown(
        f"<div class='hero-play'><div><h2>أهلاً، {esc(teacher['name'])} 🌟</h2><p>خصّصي المواد والمرفقات لكل طالب على حدة</p></div>{HERO_SVG}</div>",
        unsafe_allow_html=True,
    )

    k1, k2, k3 = st.columns(3, gap="medium")
    k1.markdown(
        f"<div class='stat-fun'><div class='lbl'>🎈 الطلاب</div><div class='num'>{len(students)}</div></div>",
        unsafe_allow_html=True,
    )
    k2.markdown(
        f"<div class='stat-fun'><div class='lbl'>📚 المقررات</div><div class='num'>{len(teacher['courses'])}</div></div>",
        unsafe_allow_html=True,
    )
    k3.markdown(
        f"<div class='stat-fun'><div class='lbl'>🧩 المحتوى المنشور</div><div class='num'>{len(items)}</div></div>",
        unsafe_allow_html=True,
    )
    st.write("")

    if nav == "نظرة عامة":
        st.markdown(
            "<div class='surface-fun'><h3 style='margin:0 0 12px 0;font-weight:800;color:#4C1D95;'>دليل الطلاب وموادهم</h3>",
            unsafe_allow_html=True,
        )
        if students:
            rows = "".join(
                f"<tr><td>{esc(s['name'])}</td><td>{esc(s['email'])}</td><td>{esc(s.get('class','عام'))}</td><td>{esc('، '.join(s.get('courses', [])) or 'لم تُضف مواد')}</td></tr>"
                for s in students
            )
            st.markdown(
                f"<table class='clean-table'><thead><tr><th>الاسم</th><th>البريد</th><th>الصف</th><th>المواد المضافة</th></tr></thead><tbody>{rows}</tbody></table>",
                unsafe_allow_html=True,
            )
        else:
            st.info("لا يوجد طلاب مسجلون حالياً.")
        st.markdown("</div>", unsafe_allow_html=True)

    elif nav == "الطلاب":
        if not students:
            st.info("لا يوجد طلاب مسجلون حالياً.")
        for s in list(students):
            sid = s["id"]
            with st.container(border=True):
                st.markdown(f"**🎒 {esc(s['name'])}** — `{esc(s['email'])}`")
                assigned = st.multiselect(
                    "المواد المضافة للطالب",
                    options=teacher["courses"],
                    default=[c for c in s.get("courses", []) if c in teacher["courses"]],
                    key=f"ms_{sid}",
                )
                del_acc = st.checkbox("حذف حساب الدخول نهائياً أيضاً عند حذف الطالب", value=False, key=f"chk_{sid}")
                c_save, c_del = st.columns(2)
                if c_save.button("💾 حفظ المواد", type="primary", key=f"sv_{sid}", use_container_width=True):
                    s["courses"] = assigned
                    save_store(store)
                    st.rerun()
                if c_del.button("🗑️ حذف الطالب", key=f"dl_{sid}", use_container_width=True):
                    store["students"] = [x for x in store["students"] if x["id"] != sid]
                    if del_acc:
                        store["users"] = [u for u in store["users"] if u["email"] != s["email"]]
                    save_store(store)
                    st.rerun()

    else:
        course = st.selectbox("المقرر الدراسي", teacher["courses"])
        enrolled_students = [s for s in students if course in s.get("courses", [])]
        student_options = {f"{s['name']} ({s['email']})": s["email"] for s in enrolled_students}

        tabs = st.tabs(["🎥 مباشر", "🎬 مسجل", "🖍️ أوراق عمل", "✏️ واجبات"])
        for tab, kind in zip(tabs, ["live", "recorded", "worksheet", "homework"]):
            with tab:
                target_mode_label = st.radio(
                    "لمن هذا المرفق/المحتوى؟",
                    ["كل طلاب المقرر", "طلاب محددون فقط"],
                    horizontal=True,
                    key=f"mode_{course}_{kind}",
                )
                selected_emails = []
                if target_mode_label == "طلاب محددون فقط":
                    picked = st.multiselect(
                        "اختاري الطلاب المستهدفين",
                        options=list(student_options.keys()),
                        key=f"picked_{course}_{kind}",
                    )
                    selected_emails = [student_options[p] for p in picked]

                with st.form(f"form_{course}_{kind}", clear_on_submit=True):
                    title = st.text_input("العنوان")
                    notes = st.text_area("ملاحظات أو رابط (يبدأ بـ https:// أو www.)", height=70)
                    uploaded = st.file_uploader("إرفاق ملف للطالب (PDF, صور, Word, إلخ)", key=f"up_{course}_{kind}")
                    submitted = st.form_submit_button("نشر المحتوى", type="primary")

                if submitted:
                    if not title.strip():
                        st.error("اكتبي عنواناً للمحتوى.")
                    elif target_mode_label == "طلاب محددون فقط" and not selected_emails:
                        st.error("اختاري طالباً واحداً على الأقل.")
                    else:
                        att_name, att_b64 = "", ""
                        if uploaded is not None:
                            att_name = uploaded.name
                            att_b64 = base64.b64encode(uploaded.getvalue()).decode("ascii")
                        store["items"].append(
                            {
                                "id": uuid.uuid4().hex[:6],
                                "author": teacher["name"],
                                "course": course,
                                "type": kind,
                                "title": title.strip(),
                                "notes": _normalize_url(notes),
                                "target_mode": "selected" if target_mode_label == "طلاب محددون فقط" else "all",
                                "target_emails": selected_emails,
                                "attachment_name": att_name,
                                "attachment_b64": att_b64,
                                "at": datetime.now().strftime("%Y-%m-%d %H:%M"),
                            }
                        )
                        save_store(store)
                        st.rerun()

                rows = [x for x in reversed(items) if x.get("course") == course and x.get("type") == kind]
                for it in rows:
                    audience_txt = (
                        "للكل"
                        if it.get("target_mode") != "selected"
                        else f"مخصص ({len(it.get('target_emails') or [])} طالب)"
                    )
                    with st.container(border=True):
                        c_info, c_act = st.columns([5, 1])
                        c_info.markdown(f"**{esc(it['title'])}** — `{audience_txt}` — *{esc(it['at'])}*")
                        if c_act.button("🗑️ حذف", key=f"del_item_{it['id']}", use_container_width=True):
                            store["items"] = [x for x in store["items"] if x.get("id") != it.get("id")]
                            save_store(store)
                            st.rerun()
                        _render_attachment_controls(it, f"t_{course}_{kind}")

else:
    apply_theme("student")
    rec = next((s for s in store["students"] if s.get("email") == user["email"]), None)
    my_courses = rec.get("courses", []) if rec else []
    items = [
        x for x in store["items"] if x.get("course") in my_courses and _item_visible_to_student(x, user["email"])
    ]

    with st.sidebar:
        st.markdown(
            f"<div style='padding:6px 4px 14px 4px;'><div style='font-size:1.45rem;font-weight:800;color:#7C3AED;'>🌈 منصتي</div><div style='font-weight:700;margin-top:6px;'>{esc(user['name'])}</div><div style='color:#64748B;font-size:0.92rem;'>بطل التعلم</div></div>",
            unsafe_allow_html=True,
        )
        s_nav = st.radio("القائمة", ["نظرة عامة", "الواجبات وأوراق العمل"], label_visibility="collapsed")
        st.markdown("---")
        if st.button("تسجيل الخروج", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    st.markdown(
        f"<div class='hero-play'><div><h2>أهلاً، {esc(user['name'])} 🚀</h2><p>مغامرتك التعليمية ومرفقاتك المخصصة بانتظارك</p></div>{HERO_SVG}</div>",
        unsafe_allow_html=True,
    )

    q = st.text_input("ابحث في دروسك", placeholder="اكتب اسم الدرس أو المادة...")

    if not my_courses:
        st.info("لم يقم المعلم بإضافة مقررات لحسابك بعد.")
    else:
        styles = [("cf-1", "#5B21B6", 40), ("cf-2", "#BE185D", 75), ("cf-3", "#B45309", 55)]
        cols = st.columns(min(3, len(my_courses)), gap="medium")
        for idx, cname in enumerate(my_courses[:3]):
            cls, color, pct = styles[idx % 3]
            cnt = len([x for x in items if x.get("course") == cname])
            cols[idx].markdown(
                f"<div class='course-fun {cls}'><div style='font-weight:700;color:#4B5563;font-size:0.88rem;'>✨ {cnt} عنصر</div><div style='color:{color};font-size:1.25rem;font-weight:800;margin-top:4px;'>{esc(cname)}</div><div class='bar-track'><div class='bar-fill' style='width:{pct}%;background:{color};'></div></div></div>",
                unsafe_allow_html=True,
            )

    st.write("")
    main_c, side_c = st.columns([2.2, 1], gap="large")
    with main_c:
        st.markdown("#### 🎯 الدروس والأنشطة")
        feed = [
            x
            for x in reversed(items)
            if not q or q.lower() in x.get("title", "").lower() or q.lower() in x.get("course", "").lower()
        ]
        if s_nav == "الواجبات وأوراق العمل":
            feed = [x for x in feed if x.get("type") in {"homework", "worksheet"}]
        if not feed:
            st.info("لا توجد عناصر مطابقة حالياً.")
        kind_map = {"live": "🎥 مباشر", "recorded": "🎬 مسجل", "worksheet": "🖍️ ورقة عمل", "homework": "✏️ واجب"}
        for it in feed:
            lbl = kind_map.get(it.get("type"), "✨ محتوى")
            with st.container(border=True):
                c1, c2 = st.columns([4, 1])
                c1.markdown(f"**{esc(it['title'])}** — *{esc(it.get('course',''))}*")
                c2.markdown(f"<span class='pill-fun'>{esc(lbl)}</span>", unsafe_allow_html=True)
                _render_attachment_controls(it, f"s_{user['email']}")
                st.caption(it.get("at", ""))

    with side_c:
        st.markdown("#### 🎒 موادي")
        for cname in my_courses:
            cnt = len([x for x in items if x.get("course") == cname])
            st.markdown(
                f"<div class='surface-fun' style='padding:14px 18px;margin-bottom:10px;display:flex;justify-content:space-between;align-items:center;'><b>{esc(cname)}</b><span class='pill-fun'>{cnt}</span></div>",
                unsafe_allow_html=True,
            )
