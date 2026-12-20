import hashlib, html, json, os, uuid
from datetime import datetime
from pathlib import Path
import streamlit as st
st.set_page_config(page_title="منصتي التعليمية", page_icon="✨", layout="wide", initial_sidebar_state="expanded")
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
def load_store() -> dict:
    data = _read_json_safe(STORE_FILE)
    if data is None:
        data = _read_json_safe(BACKUP_FILE) or _empty_store()
        save_store(data)
    data.setdefault("invite_codes", DEFAULT_CODES.copy())
    data.setdefault("users", [])
    data.setdefault("teachers", {})
    data.setdefault("students", [])
    data.setdefault("items", [])
    for s in data["students"]:
        s.setdefault("courses", [])
    return data
def save_store(data: dict) -> None:
    payload = json.dumps(data, ensure_ascii=False, indent=2)
    tmp_file = BASE_DIR / "platform_data.json.tmp"
    tmp_file.write_text(payload, encoding="utf-8")
    os.replace(tmp_file, STORE_FILE)
    try:
        BACKUP_FILE.write_text(payload, encoding="utf-8")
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
    sidebar_text = "#FFFFFF" if mode == "teacher" else "#1E293B"
    sidebar_border = "none" if mode == "teacher" else "1px solid #E2E8F0"
    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@600;700;800&family=IBM+Plex+Sans+Arabic:wght@500;600;700&display=swap');
    [data-testid="stHeaderActionElements"], .stMarkdown a[href^="#"], #MainMenu, footer {{
        display: none !important;
    }}
    /* حماية أيقونات Streamlit من استبدال الخط العربي بها */
    span[data-testid="stIconMaterial"],
    [class*="material-symbols"],
    [class*="material-icons"] {{
        font-family: 'Material Symbols Rounded', 'Material Icons' !important;
        letter-spacing: normal !important;
    }}
    .stApp, .stApp p, .stApp label, .stApp div, .stApp button, .stApp input, .stApp textarea {{
        font-family: 'IBM Plex Sans Arabic', 'Cairo', sans-serif !important;
    }}
    .stApp {{
        background:
            radial-gradient(circle at 8% 10%, #EDE9FE 0%, transparent 38%),
            radial-gradient(circle at 92% 14%, #FCE7F3 0%, transparent 38%),
            radial-gradient(circle at 50% 95%, #FEF3C7 0%, transparent 42%),
            #FAF8FF !important;
        color: #1E1B4B;
    }}
    .block-container {{
        direction: rtl;
        text-align: right;
        max-width: 1240px;
        padding: 1.5rem 2.2rem 3rem 2.2rem !important;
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
        color: {"#5B21B6" if mode == "teacher" else "#1E293B"} !important;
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
    .stTabs [data-baseweb="tab-list"] {{
        gap: 10px;
        background: #FFFFFF;
        padding: 6px;
        border-radius: 16px;
        border: 1px solid #E9D5FF;
    }}
    .stTabs [data-baseweb="tab"] {{
        border-radius: 12px !important;
        padding: 8px 18px !important;
        font-weight: 800 !important;
        color: #4C1D95 !important;
    }}
    .stTextInput input, .stTextArea textarea {{
        background: #FFFFFF !important;
        color: #1E1B4B !important;
        border: 1.5px solid #DDD6FE !important;
        border-radius: 14px !important;
        padding: 10px 14px !important;
        font-weight: 600 !important;
    }}
    .stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {{
        background: linear-gradient(135deg, #7C3AED 0%, #EC4899 60%, #F59E0B 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 14px !important;
        padding: 10px 20px !important;
        font-weight: 800 !important;
        box-shadow: 0 8px 20px rgba(124, 58, 237, 0.22) !important;
    }}
    .hero-play {{
        background: linear-gradient(125deg, #6D28D9 0%, #DB2777 55%, #F59E0B 100%);
        color: #FFFFFF;
        border-radius: 26px;
        padding: 24px 28px;
        margin-bottom: 22px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 18px;
        box-shadow: 0 16px 34px rgba(109, 40, 217, 0.18);
    }}
    .hero-play h2, .hero-play p {{ color: #FFFFFF !important; margin: 0; }}
    .hero-play h2 {{ font-size: 1.85rem; font-weight: 800; }}
    .hero-play p {{ margin-top: 6px; font-weight: 600; opacity: 0.95; }}
    .stat-fun {{
        background: #FFFFFF;
        border: 2px solid #F3E8FF;
        border-radius: 22px;
        padding: 18px 22px;
        box-shadow: 0 8px 20px rgba(124, 58, 237, 0.06);
    }}
    .stat-fun .lbl {{ color: #6B7280; font-weight: 700; font-size: 0.94rem; }}
    .stat-fun .num {{ color: #4C1D95; font-weight: 800; font-size: 2.05rem; line-height: 1.15; margin-top: 4px; }}
    .surface-fun {{
        background: #FFFFFF;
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
    .feed-fun {{
        background: #FFFFFF;
        border: 2px solid #F3E8FF;
        border-right: 6px solid #EC4899;
        border-radius: 20px;
        padding: 16px 20px;
        margin-bottom: 12px;
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: 14px;
    }}
    .pill-fun {{
        background: #FEF3C7;
        color: #92400E;
        padding: 5px 12px;
        border-radius: 999px;
        font-size: 0.84rem;
        font-weight: 800;
        white-space: nowrap;
    }}
    .clean-table {{ width: 100%; border-collapse: collapse; }}
    .clean-table th {{ background: #FAF5FF; color: #4C1D95; text-align: right; padding: 12px 14px; font-weight: 800; border-bottom: 2px solid #F3E8FF; }}
    .clean-table td {{ padding: 12px 14px; font-weight: 600; color: #1E1B4B; border-bottom: 1px solid #F5F3FF; }}
    </style>
    """, unsafe_allow_html=True)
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
                    found = next((u for u in store["users"] if u["email"] == ident and u["password_hash"] == hash_pw(pw)), None)
                    if found:
                        st.session_state["user"] = {"name": found["name"], "email": found["email"], "role": found["role"]}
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
                        store["users"].append({"name": name, "email": email, "password_hash": hash_pw(pw), "role": role})
                        uname = email.split("@")[0]
                        if role == "teacher":
                            store["teachers"][uname] = {"name": name, "email": email, "courses": ["لغتي", "رياضيات", "إنجليزي"]}
                        else:
                            store["students"].append({"id": uuid.uuid4().hex[:6], "name": name, "email": email, "class": "الصف الأول", "courses": []})
                        save_store(store)
                        st.session_state["user"] = {"name": name, "email": email, "role": role}
                        st.rerun()
elif user.get("role") == "teacher":
    apply_theme("teacher")
    uname = user["email"].split("@")[0]
    teacher = store["teachers"].setdefault(uname, {"name": user["name"], "email": user["email"], "courses": ["لغتي", "رياضيات", "إنجليزي"]})
    students = store["students"]
    items = store["items"]
    with st.sidebar:
        st.markdown(f"<div style='padding:6px 4px 14px 4px;'><div style='font-size:1.4rem;font-weight:800;'>🎨 {esc(teacher['name'])}</div><div style='opacity:0.92;font-size:0.95rem;'>ركن المعلم</div></div>", unsafe_allow_html=True)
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
        f"<div class='hero-play'><div><h2>أهلاً، {esc(teacher['name'])} 🌟</h2><p>خصّصي المواد لكل طالب وشاركي الدروس بلمسة مبهجة</p></div>{HERO_SVG}</div>",
        unsafe_allow_html=True,
    )
    k1, k2, k3 = st.columns(3, gap="medium")
    k1.markdown(f"<div class='stat-fun'><div class='lbl'>🎈 الطلاب</div><div class='num'>{len(students)}</div></div>", unsafe_allow_html=True)
    k2.markdown(f"<div class='stat-fun'><div class='lbl'>📚 المقررات</div><div class='num'>{len(teacher['courses'])}</div></div>", unsafe_allow_html=True)
    k3.markdown(f"<div class='stat-fun'><div class='lbl'>🧩 المحتوى المنشور</div><div class='num'>{len(items)}</div></div>", unsafe_allow_html=True)
    st.write("")
    if nav == "نظرة عامة":
        st.markdown("<div class='surface-fun'><h3 style='margin:0 0 12px 0;font-weight:800;color:#4C1D95;'>دليل الطلاب وموادهم</h3>", unsafe_allow_html=True)
        if students:
            rows = "".join(
                f"<tr><td>{esc(s['name'])}</td><td>{esc(s['email'])}</td><td>{esc(s.get('class','عام'))}</td><td>{esc('، '.join(s.get('courses', [])) or 'لم تُضف مواد')}</td></tr>"
                for s in students
            )
            st.markdown(f"<table class='clean-table'><thead><tr><th>الاسم</th><th>البريد</th><th>الصف</th><th>المواد المضافة</th></tr></thead><tbody>{rows}</tbody></table>", unsafe_allow_html=True)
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
        tabs = st.tabs(["🎥 مباشر", "🎬 مسجل", "🖍️ أوراق عمل", "✏️ واجبات"])
        for tab, kind in zip(tabs, ["live", "recorded", "worksheet", "homework"]):
            with tab:
                with st.form(f"form_{course}_{kind}", clear_on_submit=True):
                    title = st.text_input("العنوان")
                    notes = st.text_area("التفاصيل أو الرابط", height=80)
                    if st.form_submit_button("نشر المحتوى", type="primary") and title.strip():
                        store["items"].append({
                            "id": uuid.uuid4().hex[:6],
                            "author": teacher["name"],
                            "course": course,
                            "type": kind,
                            "title": title.strip(),
                            "notes": notes.strip(),
                            "at": datetime.now().strftime("%Y-%m-%d %H:%M"),
                        })
                        save_store(store)
                        st.rerun()
                rows = [x for x in reversed(items) if x.get("course") == course and x.get("type") == kind]
                for it in rows:
                    st.markdown(
                        f"<div class='feed-fun'><div><div style='font-weight:800;font-size:1.06rem;color:#1E1B4B;'>{esc(it['title'])}</div><div style='color:#4B5563;margin-top:4px;'>{esc(it.get('notes',''))}</div></div><div class='pill-fun'>{esc(it['at'])}</div></div>",
                        unsafe_allow_html=True,
                    )
else:
    apply_theme("student")
    rec = next((s for s in store["students"] if s.get("email") == user["email"]), None)
    my_courses = rec.get("courses", []) if rec else []
    items = [x for x in store["items"] if x.get("course") in my_courses]
    with st.sidebar:
        st.markdown(f"<div style='padding:6px 4px 14px 4px;'><div style='font-size:1.45rem;font-weight:800;color:#7C3AED;'>🌈 منصتي</div><div style='font-weight:700;margin-top:6px;'>{esc(user['name'])}</div><div style='color:#64748B;font-size:0.92rem;'>بطل التعلم</div></div>", unsafe_allow_html=True)
        s_nav = st.radio("القائمة", ["نظرة عامة", "الواجبات وأوراق العمل"], label_visibility="collapsed")
        st.markdown("---")
        if st.button("تسجيل الخروج", use_container_width=True):
            st.session_state.clear()
            st.rerun()
    st.markdown(
        f"<div class='hero-play'><div><h2>أهلاً، {esc(user['name'])} 🚀</h2><p>مغامرتك التعليمية وموادك المخصصة بانتظارك</p></div>{HERO_SVG}</div>",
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
        feed = [x for x in reversed(items) if not q or q.lower() in x.get("title", "").lower() or q.lower() in x.get("course", "").lower()]
        if s_nav == "الواجبات وأوراق العمل":
            feed = [x for x in feed if x.get("type") in {"homework", "worksheet"}]
        if not feed:
            st.info("لا توجد عناصر مطابقة حالياً.")
        kind_map = {"live": "🎥 مباشر", "recorded": "🎬 مسجل", "worksheet": "🖍️ ورقة عمل", "homework": "✏️ واجب"}
        for it in feed:
            lbl = kind_map.get(it.get("type"), "✨ محتوى")
            st.markdown(
                f"<div class='feed-fun'><div><div style='font-weight:800;font-size:1.06rem;color:#1E1B4B;'>{esc(it['title'])}</div><div style='color:#4B5563;margin-top:4px;'>{esc(it.get('course',''))} — {esc(it.get('notes',''))}</div></div><div style='text-align:left;'><span class='pill-fun'>{esc(lbl)}</span><div style='color:#94A3B8;font-size:0.8rem;margin-top:6px;'>{esc(it['at'])}</div></div></div>",
                unsafe_allow_html=True,
            )
    with side_c:
        st.markdown("#### 🎒 موادي")
        for cname in my_courses:
            cnt = len([x for x in items if x.get("course") == cname])
            st.markdown(
                f"<div class='surface-fun' style='padding:14px 18px;margin-bottom:10px;display:flex;justify-content:space-between;align-items:center;'><b>{esc(cname)}</b><span class='pill-fun'>{cnt}</span></div>",
                unsafe_allow_html=True,
            )