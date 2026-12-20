import hashlib
import json
import uuid
from datetime import datetime
from pathlib import Path
import streamlit as st

st.set_page_config(
    page_title="منصتي التعليمية",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
LOCAL_STORE = BASE_DIR / "platform_data.json"


def hash_secret(secret: str, salt: str = "edu_lavender_salt") -> str:
    return hashlib.sha256(f"{salt}:{secret}".encode("utf-8")).hexdigest()


def lavender_kids_css() -> None:
    st.markdown(
        """
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700;800&display=swap');

            html, body, .stApp {
                font-family: 'Tajawal', sans-serif !important;
                background-color: #FAF8FF;
                color: #1E1B4B;
            }
            /* اتجاه RTL منظم بدون تداخل في عناصر الإدخال */
            .block-container {
                direction: rtl;
                text-align: right;
                padding-top: 1.4rem;
                padding-bottom: 2rem;
                max-width: 1280px;
            }
            header[data-testid="stHeader"] {
                background: transparent;
            }
            /* القائمة الجانبية البنفسجية مثل الصورة */
            [data-testid="stSidebar"] {
                direction: rtl;
                text-align: right;
                background: linear-gradient(180deg, #C4B5FD 0%, #A78BFA 100%);
                border-left: none;
                min-width: 280px;
                max-width: 310px;
            }
            [data-testid="stSidebar"] .stMarkdown,
            [data-testid="stSidebar"] label,
            [data-testid="stSidebar"] p,
            [data-testid="stSidebar"] span {
                color: #FFFFFF !important;
                font-family: 'Tajawal', sans-serif !important;
                font-weight: 700;
            }
            /* تحسين حقول الإدخال داخل القائمة الجانبية */
            [data-testid="stSidebar"] input,
            [data-testid="stSidebar"] textarea {
                color: #1E1B4B !important;
                background-color: #FFFFFF !important;
                border-radius: 10px !important;
            }
            /* البانر الترحيبي البنفسجي */
            .welcome-banner {
                background: linear-gradient(135deg, #A855F7 0%, #C084FC 60%, #D8B4FE 100%);
                border-radius: 22px;
                padding: 24px 28px;
                color: #FFFFFF;
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 22px;
                box-shadow: 0 10px 25px rgba(168, 85, 247, 0.22);
            }
            .welcome-banner h2 {
                margin: 0 0 6px 0;
                font-size: 1.6rem;
                font-weight: 800;
                color: #FFFFFF;
            }
            .welcome-banner p {
                margin: 0;
                font-size: 1.02rem;
                color: #F3E8FF;
                font-weight: 500;
            }
            /* البطاقات الإحصائية الأربع */
            .stat-box {
                background: #FFFFFF;
                border: 2px solid #E9D5FF;
                border-radius: 20px;
                padding: 18px 14px;
                text-align: center;
                box-shadow: 0 6px 16px rgba(139, 92, 246, 0.07);
                margin-bottom: 18px;
            }
            .stat-box .num {
                font-size: 1.55rem;
                font-weight: 800;
                color: #6D28D9;
                margin-top: 6px;
            }
            .stat-box .lbl {
                font-size: 0.96rem;
                font-weight: 700;
                color: #4C1D95;
            }
            /* بطاقات المقررات الدراسية */
            .course-card {
                background: #FFFFFF;
                border: 2px solid #DDD6FE;
                border-radius: 22px;
                padding: 20px;
                margin-bottom: 16px;
                box-shadow: 0 6px 18px rgba(124, 58, 237, 0.08);
            }
            .course-card h4 {
                margin: 0 0 6px 0;
                color: #4C1D95;
                font-weight: 800;
                font-size: 1.2rem;
            }
            .course-card p {
                margin: 0;
                color: #64748B;
                font-size: 0.92rem;
            }
            /* بطاقة المحتوى (درس / واجب) */
            .item-card {
                background: #FFFFFF;
                border: 1.5px solid #E9D5FF;
                border-right: 6px solid #9333EA;
                border-radius: 16px;
                padding: 16px 20px;
                margin-bottom: 12px;
                box-shadow: 0 4px 12px rgba(124, 58, 237, 0.05);
            }
            /* بطاقة تسجيل الدخول */
            .login-header {
                background: linear-gradient(135deg, #9333EA 0%, #C084FC 100%);
                color: #FFFFFF;
                border-radius: 22px;
                padding: 28px;
                text-align: center;
                margin-bottom: 20px;
                box-shadow: 0 10px 24px rgba(147, 51, 234, 0.18);
            }
            .login-header h1 {
                margin: 0;
                font-size: 1.85rem;
                font-weight: 800;
                color: #FFFFFF;
            }
            .login-header p {
                margin: 6px 0 0 0;
                color: #F3E8FF;
                font-size: 1rem;
            }
            /* الأزرار */
            .stButton > button, .stFormSubmitButton > button {
                border-radius: 12px !important;
                font-family: 'Tajawal', sans-serif !important;
                font-weight: 800 !important;
                font-size: 0.98rem !important;
                border: 1.5px solid #DDD6FE !important;
            }
            .stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {
                background: linear-gradient(90deg, #7C3AED 0%, #9333EA 100%) !important;
                color: #FFFFFF !important;
                border: none !important;
            }
            /* التبويبات */
            .stTabs [data-baseweb="tab-list"] {
                gap: 8px;
                margin-bottom: 12px;
            }
            .stTabs [data-baseweb="tab"] {
                background: #FFFFFF;
                border: 1.5px solid #E9D5FF;
                border-radius: 12px;
                padding: 8px 18px;
                font-weight: 700;
                color: #4C1D95;
            }
            .stTabs [aria-selected="true"] {
                background: #7C3AED !important;
                color: #FFFFFF !important;
                border-color: #7C3AED !important;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def default_db() -> dict:
    # المعلمات يُضفن من قاعدة البيانات فقط (platform_data.json / db_sheets)
    return {
        "teachers": {
            "elaf": {
                "username": "elaf",
                "name": "أ. إيلاف",
                "email": "Eemsb2004@icloud.com",
                "password_hash": hash_secret("Elaf@2026"),
                "bio": "معلمة المرحلة الابتدائية",
                "courses": ["لغتي", "رياضيات", "إنجليزي"],
            },
            "fatima": {
                "username": "fatima",
                "name": "أ. فاطمة",
                "email": "fatima@school.local",
                "password_hash": hash_secret("Fatima@2026"),
                "bio": "معلمة العلوم والرياضيات",
                "courses": ["علوم", "رياضيات"],
            },
        },
        "students": [
            {
                "id": "st_1",
                "username": "sara",
                "email": "sara@school.local",
                "name": "سارة العلي",
                "password_hash": hash_secret("1111"),
                "teacher_username": "elaf",
                "courses": ["لغتي", "رياضيات"],
            },
            {
                "id": "st_2",
                "username": "noura",
                "email": "noura@school.local",
                "name": "نورة القحطاني",
                "password_hash": hash_secret("2222"),
                "teacher_username": "elaf",
                "courses": ["لغتي", "إنجليزي"],
            },
            {
                "id": "st_3",
                "username": "faisal",
                "email": "faisal@school.local",
                "name": "فيصل الشمري",
                "password_hash": hash_secret("3333"),
                "teacher_username": "elaf",
                "courses": ["رياضيات"],
            },
        ],
        "items": [],
        "submissions": [],
    }


def save_store(data: dict) -> None:
    LOCAL_STORE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def load_store() -> dict:
    if not LOCAL_STORE.exists():
        data = default_db()
        save_store(data)
        return data
    try:
        data = json.loads(LOCAL_STORE.read_text(encoding="utf-8"))
    except Exception:
        data = default_db()
        save_store(data)
        return data

    if not isinstance(data, dict):
        data = default_db()

    teachers = data.get("teachers")
    if not isinstance(teachers, dict) or not teachers:
        data["teachers"] = default_db()["teachers"]
    else:
        normalized = {}
        for k, v in teachers.items():
            if not isinstance(v, dict):
                continue
            uname = (v.get("username") or str(k).split("@")[0]).strip().lower()
            v["username"] = uname
            v.setdefault("name", uname)
            v.setdefault("email", "")
            v.setdefault("bio", "معلمة")
            v.setdefault("courses", ["لغتي"])
            v.setdefault("password_hash", hash_secret("Elaf@2026"))
            normalized[uname] = v
        data["teachers"] = normalized

    raw_students = data.get("students") if isinstance(data.get("students"), list) else []
    fixed_students = []
    first_teacher = next(iter(data["teachers"].keys()), "elaf")
    for idx, s in enumerate(raw_students):
        if isinstance(s, dict):
            s.setdefault("id", f"st_{idx+1}")
            s.setdefault("username", f"student{idx+1}")
            s.setdefault("email", f"student{idx+1}@school.local")
            s.setdefault("name", f"طالب {idx+1}")
            if "password_hash" not in s:
                s["password_hash"] = hash_secret(str(s.pop("pin", "1234")))
            s.setdefault("teacher_username", first_teacher)
            s.setdefault("courses", [])
            fixed_students.append(s)
    data["students"] = fixed_students
    data["items"] = data.get("items") if isinstance(data.get("items"), list) else []
    data["submissions"] = data.get("submissions") if isinstance(data.get("submissions"), list) else []
    return data


def sync_gsheets(action: str, payload: dict | None = None) -> None:
    try:
        import db_sheets  # type: ignore

        for fn_name in ("sync_platform_data", "save_platform_data", "log_activity"):
            if hasattr(db_sheets, fn_name):
                fn = getattr(db_sheets, fn_name)
                try:
                    fn(payload if fn_name != "log_activity" else action)
                except TypeError:
                    fn()
                return
    except Exception:
        pass


def authenticate_user(store: dict, identifier: str, password: str):
    ident = identifier.strip().lower()
    pw_hash = hash_secret(password)

    for uname, t in store["teachers"].items():
        if ident in {uname.lower(), t.get("email", "").strip().lower()}:
            if t.get("password_hash") == pw_hash:
                return "teacher", uname
            return None, None

    for s in store.get("students", []):
        if ident in {s.get("username", "").strip().lower(), s.get("email", "").strip().lower()}:
            if s.get("password_hash") == pw_hash:
                return "student", s["id"]
            return None, None

    return None, None


def auth_screen(store: dict) -> None:
    col_l, col_mid, col_r = st.columns([1, 1.8, 1])
    with col_mid:
        st.markdown(
            """
            <div class="login-header">
                <h1>🎓 منصتي التعليمية</h1>
                <p>أدخل اسم المستخدم وكلمة المرور للوصول إلى حسابك</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.form("unified_login_form"):
            identifier = st.text_input("اسم المستخدم أو البريد الإلكتروني", placeholder="مثال: elaf أو sara")
            password = st.text_input("كلمة المرور", type="password")
            if st.form_submit_button("تسجيل الدخول", type="primary", use_container_width=True):
                role, user_id = authenticate_user(store, identifier, password)
                if not role:
                    st.error("بيانات الدخول غير صحيحة.")
                elif role == "teacher":
                    st.session_state["role"] = "teacher"
                    st.session_state["teacher_username"] = user_id
                    st.rerun()
                else:
                    st.session_state["role"] = "student"
                    st.session_state["student_id"] = user_id
                    st.rerun()


def render_student_portal(store: dict, student: dict) -> None:
    teacher = store["teachers"].get(student.get("teacher_username", ""), {})
    student_courses = student.get("courses") or teacher.get("courses") or ["عام"]

    with st.sidebar:
        st.markdown(
            f"""
            <div style="text-align:center; padding: 12px 0 18px 0;">
                <div style="font-size:3.2rem; line-height:1;">🧒</div>
                <div style="font-size:1.3rem; font-weight:800; color:#FFFFFF; margin-top:8px;">{student['name']}</div>
                <div style="font-size:0.9rem; color:#F3E8FF;">@{student.get('username', '')}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("### 📚 مقرراتي")
        active_course = st.radio("اختر المقرر", student_courses, label_visibility="collapsed")
        st.divider()
        if st.button("تسجيل الخروج", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    st.markdown(
        f"""
        <div class="welcome-banner">
            <div>
                <h2>أهلاً بعودتك، {student['name']}! ✨</h2>
                <p>المقرر الحالي: {active_course} — المعلمة: {teacher.get('name', '—')}</p>
            </div>
            <div style="font-size:3.4rem; line-height:1;">💜</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    my_items = [
        it for it in store["items"]
        if it.get("teacher_username") == student.get("teacher_username")
        and it.get("course") == active_course
        and it.get("student_id") in (None, student["id"])
    ]
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(f"<div class='stat-box'><div class='lbl'>🎥 الدروس المباشرة</div><div class='num'>{sum(1 for x in my_items if x['type']=='live')}</div></div>", unsafe_allow_html=True)
    c2.markdown(f"<div class='stat-box'><div class='lbl'>🎬 الدروس المسجلة</div><div class='num'>{sum(1 for x in my_items if x['type']=='recorded')}</div></div>", unsafe_allow_html=True)
    c3.markdown(f"<div class='stat-box'><div class='lbl'>📄 أوراق العمل</div><div class='num'>{sum(1 for x in my_items if x['type']=='worksheet')}</div></div>", unsafe_allow_html=True)
    c4.markdown(f"<div class='stat-box'><div class='lbl'>📝 الواجبات</div><div class='num'>{sum(1 for x in my_items if x['type']=='homework')}</div></div>", unsafe_allow_html=True)

    sections = [
        ("🎥 الدروس المباشرة", "live"),
        ("🎬 الدروس المسجلة", "recorded"),
        ("📄 أوراق العمل", "worksheet"),
        ("📝 الواجبات", "homework"),
    ]
    tabs = st.tabs([lbl for lbl, _ in sections])

    for tab, (label, sec_type) in zip(tabs, sections):
        with tab:
            matching = [it for it in my_items if it.get("type") == sec_type]
            if not matching:
                st.info(f"لا توجد {label} لمقرر {active_course} حالياً.")
            else:
                for it in reversed(matching):
                    st.markdown(
                        f"""
                        <div class="item-card">
                            <h4 style="margin:0 0 6px; color:#4C1D95; font-weight:800;">{it['title']}</h4>
                            <div style="color:#334155;">{it.get('notes') or 'بدون ملاحظات'}</div>
                            <div style="color:#7C3AED; font-size:0.88rem; margin-top:8px;">
                                {f"الموعد: {it['due_date']}" if it.get('due_date') else f"التاريخ: {it['created_at']}"}
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    if it.get("url"):
                        st.link_button("ابدأ الآن", it["url"])


def render_teacher_portal(store: dict, current_uname: str) -> None:
    teacher = store["teachers"][current_uname]
    teacher_students = [s for s in store.get("students", []) if s.get("teacher_username") == current_uname]

    with st.sidebar:
        st.markdown(
            f"""
            <div style="text-align:center; padding: 12px 0 18px 0;">
                <div style="font-size:3.2rem; line-height:1;">👩‍🏫</div>
                <div style="font-size:1.3rem; font-weight:800; color:#FFFFFF; margin-top:8px;">{teacher['name']}</div>
                <div style="font-size:0.9rem; color:#F3E8FF;">@{teacher['username']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.expander("📚 المقررات", expanded=False):
            st.write("، ".join(teacher.get("courses", [])))
            new_course = st.text_input("مقرر جديد", placeholder="علوم")
            if st.button("إضافة مقرر", use_container_width=True) and new_course.strip():
                c_clean = new_course.strip()
                if c_clean not in teacher["courses"]:
                    teacher["courses"].append(c_clean)
                    save_store(store)
                    sync_gsheets("course_added", store)
                    st.rerun()

        st.markdown(f"### 🧒 الطلاب ({len(teacher_students)})")
        with st.expander("➕ إضافة طالب", expanded=False):
            st_name = st.text_input("الاسم", key="new_st_name")
            st_user = st.text_input("اسم المستخدم", key="new_st_user")
            st_email = st.text_input("البريد (اختياري)", key="new_st_email")
            st_pw = st.text_input("كلمة المرور", type="password", key="new_st_pw")
            st_courses = st.multiselect(
                "المقررات",
                options=teacher.get("courses", ["لغتي"]),
                default=teacher.get("courses", ["لغتي"])[:1],
                key="new_st_courses",
            )
            if st.button("حفظ الطالب", type="primary", use_container_width=True):
                uname_s = st_user.strip().lower()
                if not st_name.strip() or not uname_s or not st_pw:
                    st.error("أدخلي الاسم، اسم المستخدم، وكلمة المرور.")
                elif any(s.get("username", "").lower() == uname_s for s in store["students"]):
                    st.error("اسم المستخدم مستخدم مسبقاً.")
                else:
                    store.setdefault("students", []).append({
                        "id": f"st_{uuid.uuid4().hex[:6]}",
                        "username": uname_s,
                        "email": st_email.strip() or f"{uname_s}@school.local",
                        "name": st_name.strip(),
                        "password_hash": hash_secret(st_pw),
                        "teacher_username": current_uname,
                        "courses": st_courses or teacher.get("courses", ["عام"]),
                    })
                    save_store(store)
                    sync_gsheets("student_added", store)
                    st.rerun()

        student_labels = {s["id"]: s["name"] for s in teacher_students}
        selected_student_id = (
            st.radio("اختاري طالباً", options=list(student_labels.keys()), format_func=lambda sid: student_labels[sid])
            if student_labels
            else None
        )

        st.divider()
        if st.button("تسجيل الخروج", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    st.markdown(
        f"""
        <div class="welcome-banner">
            <div>
                <h2>أهلاً بك، {teacher['name']}! 🌟</h2>
                <p>إدارة الطلاب والمقررات والدروس والواجبات بسهولة</p>
            </div>
            <div style="font-size:3.2rem; line-height:1;">🎓</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    t_items = [it for it in store["items"] if it.get("teacher_username") == current_uname]
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(f"<div class='stat-box'><div class='lbl'>🧒 الطلاب</div><div class='num'>{len(teacher_students)}</div></div>", unsafe_allow_html=True)
    c2.markdown(f"<div class='stat-box'><div class='lbl'>📚 المقررات</div><div class='num'>{len(teacher.get('courses', []))}</div></div>", unsafe_allow_html=True)
    c3.markdown(f"<div class='stat-box'><div class='lbl'>🎬 الدروس</div><div class='num'>{sum(1 for x in t_items if x['type'] in ('live','recorded'))}</div></div>", unsafe_allow_html=True)
    c4.markdown(f"<div class='stat-box'><div class='lbl'>📝 الواجبات والأوراق</div><div class='num'>{sum(1 for x in t_items if x['type'] in ('worksheet','homework'))}</div></div>", unsafe_allow_html=True)

    selected_student = next((s for s in teacher_students if s["id"] == selected_student_id), None)
    if not selected_student:
        st.info("أضيفي طالباً من القائمة الجانبية لبدء الإدارة.")
        return

    student_courses = selected_student.get("courses") or teacher.get("courses") or ["عام"]

    st.markdown(f"### 🎒 مقررات الطالب: {selected_student['name']}")
    cols = st.columns(min(len(student_courses), 3) or 1)
    for idx, cname in enumerate(student_courses):
        with cols[idx % len(cols)]:
            st.markdown(
                f"""
                <div class="course-card">
                    <h4>📘 {cname}</h4>
                    <p>اضغطي على المقرر بالأسفل لإدارة الدروس والواجبات</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    active_course = st.selectbox("المقرر النشط", student_courses, key=f"course_pick_{selected_student['id']}")

    with st.expander("⚙️ التحكم بالطالب (تعديل / كلمة المرور / حذف)", expanded=False):
        cc1, cc2, cc3 = st.columns(3)
        with cc1:
            edit_name = st.text_input("اسم الطالب", value=selected_student["name"], key=f"ename_{selected_student['id']}")
        with cc2:
            edit_email = st.text_input("البريد", value=selected_student.get("email", ""), key=f"eemail_{selected_student['id']}")
        with cc3:
            reset_pw = st.text_input("كلمة مرور جديدة", type="password", key=f"pw_{selected_student['id']}")
        updated_courses = st.multiselect(
            "المقررات المسجل فيها",
            options=sorted(set(teacher.get("courses", []) + student_courses)),
            default=student_courses,
            key=f"edit_courses_{selected_student['id']}",
        )
        bs, bd = st.columns([2, 1])
        with bs:
            if st.button("حفظ التعديلات", type="primary", use_container_width=True, key=f"save_{selected_student['id']}"):
                selected_student["name"] = edit_name.strip() or selected_student["name"]
                selected_student["email"] = edit_email.strip() or selected_student.get("email", "")
                if reset_pw.strip():
                    selected_student["password_hash"] = hash_secret(reset_pw.strip())
                selected_student["courses"] = updated_courses
                save_store(store)
                sync_gsheets("student_updated", store)
                st.rerun()
        with bd:
            confirm_del = st.checkbox("تأكيد الحذف", key=f"cdel_{selected_student['id']}")
            if st.button("حذف الطالب", use_container_width=True, key=f"del_{selected_student['id']}"):
                if confirm_del:
                    sid = selected_student["id"]
                    store["students"] = [s for s in store["students"] if s["id"] != sid]
                    store["items"] = [it for it in store["items"] if it.get("student_id") != sid]
                    store["submissions"] = [sub for sub in store["submissions"] if f"|{sid}|" not in sub.get("key", "")]
                    save_store(store)
                    sync_gsheets("student_deleted", store)
                    st.rerun()
                else:
                    st.warning("فعّلي تأكيد الحذف أولاً.")

    sections = [
        ("🎥 الدروس المباشرة", "live"),
        ("🎬 الدروس المسجلة", "recorded"),
        ("📄 أوراق العمل", "worksheet"),
        ("📝 الواجبات", "homework"),
    ]
    tabs = st.tabs([label for label, _ in sections])

    for tab, (label, sec_type) in zip(tabs, sections):
        with tab:
            with st.expander(f"➕ إضافة إلى {label} ({active_course})", expanded=False):
                with st.form(f"form_{selected_student['id']}_{active_course}_{sec_type}", clear_on_submit=True):
                    title = st.text_input("العنوان")
                    url = st.text_input("الرابط المرفق (اختياري للواجب)")
                    due_date = st.text_input("الموعد / آخر تسليم (اختياري)")
                    notes = st.text_area("وصف أو تعليمات", height=75)
                    if st.form_submit_button("حفظ ونشر", type="primary"):
                        if not title.strip():
                            st.error("أدخلي العنوان.")
                        else:
                            store["items"].append({
                                "id": uuid.uuid4().hex[:8],
                                "teacher_username": current_uname,
                                "student_id": selected_student["id"],
                                "course": active_course,
                                "type": sec_type,
                                "title": title.strip(),
                                "url": url.strip(),
                                "due_date": due_date.strip(),
                                "notes": notes.strip(),
                                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
                            })
                            save_store(store)
                            sync_gsheets("item_added", store)
                            st.rerun()

            matching = [
                it for it in store["items"]
                if it.get("teacher_username") == current_uname
                and it.get("course") == active_course
                and it.get("type") == sec_type
                and it.get("student_id") in (None, selected_student["id"])
            ]

            if not matching:
                st.info(f"لا توجد {label} لمقرر {active_course} بعد.")
            else:
                for it in reversed(matching):
                    st.markdown(
                        f"""
                        <div class="item-card">
                            <h4 style="margin:0 0 6px; color:#4C1D95; font-weight:800;">{it['title']}</h4>
                            <div style="color:#334155;">{it.get('notes') or 'بدون وصف'}</div>
                            <div style="color:#7C3AED; font-size:0.86rem; margin-top:8px;">
                                {it['created_at']}
                                {f" • الموعد: {it['due_date']}" if it.get('due_date') else ""}
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    cl, cd = st.columns([6, 1])
                    with cl:
                        if it.get("url"):
                            st.link_button("فتح الرابط", it["url"])
                    with cd:
                        if st.button("حذف", key=f"del_{it['id']}_{selected_student['id']}"):
                            store["items"] = [x for x in store["items"] if x["id"] != it["id"]]
                            save_store(store)
                            st.rerun()


lavender_kids_css()
store = load_store()
role = st.session_state.get("role")

if role == "student":
    student = next((s for s in store.get("students", []) if s["id"] == st.session_state.get("student_id")), None)
    if student:
        render_student_portal(store, student)
    else:
        auth_screen(store)
elif role == "teacher" and st.session_state.get("teacher_username") in store["teachers"]:
    render_teacher_portal(store, st.session_state["teacher_username"])
else:
    auth_screen(store)