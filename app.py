
import io
import hmac
from datetime import date, datetime

import pandas as pd
import plotly.express as px
import streamlit as st

from database import test_connection
from services import (
    list_departments, add_department, update_department, delete_department,
    list_employees, add_employee, update_employee, delete_employee, email_exists,
    list_tasks, add_task, update_task, delete_task, dashboard_summary
)
from validators import required_text, valid_phone, valid_email, valid_date_range


st.set_page_config(
    page_title="篝火企业数字化管理系统",
    page_icon="🏢",
    layout="wide"
)

st.markdown("""
<style>
:root { --ink:#172b4d; --muted:#64748b; --line:#dce7f5; --blue:#2563eb; }
.stApp { background:linear-gradient(135deg,#f7fbff 0%,#eef5ff 48%,#f8fbff 100%); color:var(--ink); }
.main .block-container { max-width:1440px; padding-top:1.35rem; padding-bottom:2.5rem; }
[data-testid="stSidebar"] { background:linear-gradient(180deg,#edf5ff 0%,#f8fbff 100%); border-right:1px solid #dce8f7; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:#385273; }
[data-testid="stMetric"] { background:rgba(255,255,255,.92); border:1px solid #dce7f5; padding:16px 18px; border-radius:16px; box-shadow:0 5px 18px rgba(39,86,145,.06); }
[data-testid="stTabs"] button { border-radius:10px 10px 0 0; }
.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button { border-radius:10px; font-weight:600; }
[data-testid="stDataFrame"], [data-testid="stTable"] { border:1px solid #dce7f5; border-radius:12px; overflow:hidden; }
[data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea, [data-testid="stSelectbox"] div[data-baseweb="select"] { border-radius:10px; }
h1,h2,h3 { color:#16345c; letter-spacing:-.02em; }
[data-testid="stAlert"] { border-radius:12px; }
</style>
""", unsafe_allow_html=True)


# -------------------- 权限控制 --------------------

def is_admin():
    return st.session_state.get("_is_admin", False)


def require_admin():
    """访客点击写入按钮时提示权限不足，并阻止写入。"""
    if not is_admin():
        st.warning("🔒 当前为访客模式，暂无修改权限，请管理员登录后再操作。")
        return False
    return True


def render_admin_login():
    """侧边栏管理员登录与退出。"""
    st.sidebar.divider()
    st.sidebar.subheader("🔐 管理员权限")

    if is_admin():
        st.sidebar.success("管理员已登录")
        if st.sidebar.button("退出管理员登录", use_container_width=True):
            st.session_state["_is_admin"] = False
            st.rerun()
    else:
        st.sidebar.info("当前为访客模式")
        with st.sidebar.form("admin_login_form"):
            username = st.text_input("管理员账号")
            password = st.text_input("管理员密码", type="password")
            submitted = st.form_submit_button(
                "管理员登录",
                use_container_width=True
            )

        if submitted:
            expected_user = str(st.secrets.get("ADMIN_USERNAME", ""))
            expected_password = str(st.secrets.get("ADMIN_PASSWORD", ""))

            user_ok = hmac.compare_digest(username, expected_user)
            password_ok = hmac.compare_digest(password, expected_password)

            if expected_user and expected_password and user_ok and password_ok:
                st.session_state["_is_admin"] = True
                st.rerun()
            else:
                st.sidebar.error("账号或密码错误，请重新输入。")


# -------------------- 通用辅助函数 --------------------

def show_error(exc):
    """把常见数据库/业务异常翻译成可理解的中文原因。"""
    msg = str(exc)
    low = msg.lower()

    if isinstance(exc, PermissionError):
        reason = str(exc)
    elif "duplicate entry" in low:
        reason = "数据重复：该邮箱、部门名称或其他唯一字段已存在，请修改后重试。"
    elif "foreign key constraint fails" in low:
        reason = "关联数据冲突：该记录仍被其他员工或任务引用，请先处理关联记录。"
    elif "cannot delete or update a parent row" in low:
        reason = "无法删除：该部门仍有关联的员工或任务，请先调整关联数据。"
    elif "access denied" in low:
        reason = "数据库拒绝访问：请检查数据库用户名和密码。"
    elif "unknown database" in low:
        reason = "数据库不存在：请确认数据库名称，并先创建数据表。"
    elif "can't connect" in low or "connection refused" in low or "2003" in low:
        reason = "无法连接数据库：请检查数据库主机地址和端口是否正确。"
    elif "doesn't exist" in low and "table" in low:
        reason = "数据表不存在：请先创建数据表。"
    elif "data too long" in low:
        reason = "输入内容超出数据表字段长度，请缩短后重试。"
    elif "incorrect date" in low or "out of range" in low:
        reason = "日期或数值不符合数据库要求，请检查输入内容。"
    else:
        reason = f"操作未完成，原因：{msg}"

    st.error(f"❌ 操作失败\n\n{reason}")


def show_success(message):
    st.session_state["_success_toast"] = message


COLUMN_LABELS = {
    "employee_id": "员工编号",
    "employee_name": "员工姓名",
    "gender": "性别",
    "phone": "手机号码",
    "email": "电子邮箱",
    "department_id": "部门编号",
    "department_name": "所属部门",
    "position": "职位",
    "hire_date": "入职日期",
    "status": "员工状态",
    "created_at": "创建时间",
    "description": "部门描述",
    "task_id": "任务编号",
    "task_title": "任务名称",
    "task_description": "任务描述",
    "assigned_to": "负责人编号",
    "priority": "优先级",
    "task_status": "任务状态",
    "start_date": "开始日期",
    "due_date": "截止日期",
    "completed_at": "完成时间"
}


def display_df(rows):
    return pd.DataFrame(rows).rename(columns=COLUMN_LABELS)


def to_excel(df):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="数据")
    return output.getvalue()


# -------------------- 数据驾驶舱 --------------------

def dashboard():
    st.title("🔥 篝火企业数据驾驶舱")
    st.caption("篝火企业基础数据、员工分布与任务执行情况总览")

    try:
        summary = dashboard_summary()
        departments = list_departments()
        employees = list_employees()
        tasks = list_tasks()
    except Exception as exc:
        show_error(exc)
        return

    a, b, c, d = st.columns(4)
    a.metric("员工总数", summary["employees"])
    b.metric("部门数量", summary["departments"])
    c.metric("任务总数", summary["tasks"])

    rate = (
        summary["completed"] / summary["tasks"] * 100
        if summary["tasks"] else 0
    )
    d.metric("任务完成率", f"{rate:.1f}%")

    left, right = st.columns(2)

    with left:
        st.subheader("各部门员工人数")
        if employees:
            df = pd.DataFrame(employees)
            counts = (
                df.groupby("department_name", dropna=False)
                .size()
                .reset_index(name="员工人数")
            )
            counts["department_name"] = counts["department_name"].fillna("未分配部门")
            fig = px.bar(
                counts,
                x="department_name",
                y="员工人数",
                text="员工人数"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("暂无员工数据。")

    with right:
        st.subheader("任务状态分布")
        if tasks:
            df = pd.DataFrame(tasks)
            counts = df["task_status"].fillna("未设置").value_counts().reset_index()
            counts.columns = ["任务状态", "数量"]
            fig = px.pie(
                counts,
                names="任务状态",
                values="数量",
                hole=0.4
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("暂无任务数据。")

    st.subheader("最近员工记录")
    if employees:
        st.dataframe(
            display_df(employees).head(10),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("暂无员工记录。")


# -------------------- 员工管理 --------------------

def employee_page():
    st.title("👥 员工信息管理")
    st.caption("员工新增、查询、修改、删除及 Excel 导出")

    try:
        departments = list_departments()
        employees = list_employees()
    except Exception as exc:
        show_error(exc)
        return

    if not departments:
        st.warning("请先进入“部门信息管理”建立至少一个部门。")
        return

    dept_options = {
        f"{x['department_name']}（编号：{x['department_id']}）": x["department_id"]
        for x in departments
    }

    add_tab, view_tab, edit_tab, delete_tab = st.tabs([
        "➕ 添加员工", "📋 员工列表", "✏️ 修改员工", "🗑️ 删除员工"
    ])

    with add_tab:
        with st.form("employee_add", clear_on_submit=True):
            x, y = st.columns(2)
            with x:
                name = st.text_input("员工姓名 *")
                gender = st.selectbox("性别 *", ["男", "女", "其他"])
                phone = st.text_input("手机号码 *", max_chars=11, placeholder="必须为11位数字")
                email = st.text_input("邮箱 *", placeholder="name@example.com")
            with y:
                dept = st.selectbox("所属部门 *", list(dept_options))
                position = st.text_input("职位 *")
                hire_date = st.date_input("入职日期", value=date.today())
                status = st.selectbox("员工状态", ["在职", "试用期", "离职"])

            submit = st.form_submit_button(
                "保存员工信息", type="primary", use_container_width=True
            )

        if submit:
            if not require_admin():
                pass
            else:
                checks = [
                    required_text(name, "员工姓名", 100),
                    valid_phone(phone),
                    valid_email(email),
                    required_text(position, "职位", 100)
                ]
                errors = [message for ok, message in checks if not ok]

                if errors:
                    for message in errors:
                        st.error(message)
                elif email_exists(email.strip()):
                    st.error("该邮箱已被使用，请更换邮箱。")
                else:
                    data = dict(
                        employee_name=name.strip(),
                        gender=gender,
                        phone=phone.strip(),
                        email=email.strip(),
                        department_id=dept_options[dept],
                        position=position.strip(),
                        hire_date=hire_date,
                        status=status
                    )
                    try:
                        add_employee(data)
                        show_success("添加员工成功")
                        st.rerun()
                    except Exception as exc:
                        show_error(exc)

    with view_tab:
        if employees:
            df = display_df(employees)
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.download_button(
                "下载员工 Excel",
                to_excel(df),
                "员工信息表.xlsx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        else:
            st.info("暂无员工数据。")

    with edit_tab:
        if not employees:
            st.info("暂无员工可修改。")
        else:
            emp_options = {
                f"{e['employee_name']}（编号：{e['employee_id']}）": e
                for e in employees
            }
            selected = st.selectbox(
                "选择员工", list(emp_options), key="employee_edit_select"
            )
            emp = emp_options[selected]

            current_dept = next(
                (k for k, v in dept_options.items() if v == emp["department_id"]),
                list(dept_options)[0]
            )
            gender_values = ["男", "女", "其他"]
            status_values = ["在职", "试用期", "离职"]

            with st.form("employee_edit"):
                x, y = st.columns(2)
                with x:
                    name = st.text_input("员工姓名 *", value=emp["employee_name"] or "")
                    gender = st.selectbox(
                        "性别 *",
                        gender_values,
                        index=gender_values.index(emp["gender"])
                        if emp["gender"] in gender_values else 0
                    )
                    phone = st.text_input(
                        "手机号码 *", value=emp["phone"] or "", max_chars=11
                    )
                    email = st.text_input("邮箱 *", value=emp["email"] or "")
                with y:
                    dept = st.selectbox(
                        "所属部门 *",
                        list(dept_options),
                        index=list(dept_options).index(current_dept)
                    )
                    position = st.text_input("职位 *", value=emp["position"] or "")
                    hire_value = emp["hire_date"] or date.today()
                    if isinstance(hire_value, datetime):
                        hire_value = hire_value.date()
                    hire_date = st.date_input("入职日期", value=hire_value)
                    status = st.selectbox(
                        "员工状态",
                        status_values,
                        index=status_values.index(emp["status"])
                        if emp["status"] in status_values else 0
                    )

                submit = st.form_submit_button(
                    "保存修改", type="primary", use_container_width=True
                )

            if submit:
                if not require_admin():
                    pass
                else:
                    checks = [
                        required_text(name, "员工姓名", 100),
                        valid_phone(phone),
                        valid_email(email),
                        required_text(position, "职位", 100)
                    ]
                    errors = [message for ok, message in checks if not ok]

                    if errors:
                        for message in errors:
                            st.error(message)
                    elif email_exists(email.strip(), emp["employee_id"]):
                        st.error("该邮箱已被其他员工使用。")
                    else:
                        data = dict(
                            employee_name=name.strip(),
                            gender=gender,
                            phone=phone.strip(),
                            email=email.strip(),
                            department_id=dept_options[dept],
                            position=position.strip(),
                            hire_date=hire_date,
                            status=status
                        )
                        try:
                            update_employee(emp["employee_id"], data)
                            show_success("修改员工信息成功")
                            st.rerun()
                        except Exception as exc:
                            show_error(exc)

    with delete_tab:
        if not employees:
            st.info("暂无员工可删除。")
        else:
            emp_options = {
                f"{e['employee_name']}（编号：{e['employee_id']}）": e
                for e in employees
            }
            selected = st.selectbox(
                "选择要删除的员工",
                list(emp_options),
                key="employee_delete_select"
            )
            emp = emp_options[selected]
            st.warning("删除员工后，其负责的任务负责人会变为未分配。")
            confirm = st.checkbox("我确认删除该员工")

            if st.button("确认删除员工", type="primary", disabled=not confirm):
                if not require_admin():
                    pass
                else:
                    try:
                        delete_employee(emp["employee_id"])
                        show_success("删除员工成功")
                        st.rerun()
                    except Exception as exc:
                        show_error(exc)


# -------------------- 部门管理 --------------------

def department_page():
    st.title("🏬 部门信息管理")

    try:
        departments = list_departments()
    except Exception as exc:
        show_error(exc)
        return

    add_tab, view_tab, edit_tab, delete_tab = st.tabs([
        "➕ 添加部门", "📋 部门列表", "✏️ 修改部门", "🗑️ 删除部门"
    ])

    with add_tab:
        with st.form("department_add", clear_on_submit=True):
            name = st.text_input("部门名称 *")
            desc = st.text_area("部门描述")
            submit = st.form_submit_button("保存部门", type="primary")

        if submit:
            if not require_admin():
                pass
            else:
                ok, result = required_text(name, "部门名称", 100)
                if not ok:
                    st.error(result)
                else:
                    try:
                        add_department(result, desc.strip())
                        show_success("添加部门成功")
                        st.rerun()
                    except Exception as exc:
                        show_error(exc)

    with view_tab:
        if departments:
            df = display_df(departments)
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.download_button(
                "下载部门 Excel",
                to_excel(df),
                "部门信息表.xlsx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        else:
            st.info("暂无部门数据。")

    with edit_tab:
        if departments:
            options = {
                f"{x['department_name']}（编号：{x['department_id']}）": x
                for x in departments
            }
            selected = st.selectbox(
                "选择部门", list(options), key="department_edit_select"
            )
            dep = options[selected]

            with st.form("department_edit"):
                name = st.text_input(
                    "部门名称 *", value=dep["department_name"] or ""
                )
                desc = st.text_area(
                    "部门描述", value=dep["description"] or ""
                )
                submit = st.form_submit_button("保存修改", type="primary")

            if submit:
                if not require_admin():
                    pass
                else:
                    ok, result = required_text(name, "部门名称", 100)
                    if not ok:
                        st.error(result)
                    else:
                        try:
                            update_department(
                                dep["department_id"], result, desc.strip()
                            )
                            show_success("修改部门成功")
                            st.rerun()
                        except Exception as exc:
                            show_error(exc)
        else:
            st.info("暂无部门可修改。")

    with delete_tab:
        if departments:
            options = {
                f"{x['department_name']}（编号：{x['department_id']}）": x
                for x in departments
            }
            selected = st.selectbox(
                "选择要删除的部门",
                list(options),
                key="department_delete_select"
            )
            dep = options[selected]
            st.warning("删除部门后，员工和任务关联的部门字段会变为未分配。")
            confirm = st.checkbox("我确认删除该部门")

            if st.button("确认删除部门", type="primary", disabled=not confirm):
                if not require_admin():
                    pass
                else:
                    try:
                        delete_department(dep["department_id"])
                        show_success("删除部门成功")
                        st.rerun()
                    except Exception as exc:
                        show_error(exc)
        else:
            st.info("暂无部门可删除。")


# -------------------- 任务管理 --------------------

def task_page():
    st.title("📌 工作任务管理")

    try:
        departments = list_departments()
        employees = list_employees()
        tasks = list_tasks()
    except Exception as exc:
        show_error(exc)
        return

    if not departments:
        st.warning("请先建立部门，再创建任务。")
        return

    dept_options = {
        f"{x['department_name']}（编号：{x['department_id']}）": x["department_id"]
        for x in departments
    }
    employee_options = {"暂不分配负责人": None}
    employee_options.update({
        f"{x['employee_name']}（编号：{x['employee_id']}）": x["employee_id"]
        for x in employees
    })

    priorities = ["低", "普通", "高", "紧急"]
    statuses = ["待开始", "进行中", "已完成", "已取消"]

    add_tab, view_tab, edit_tab, delete_tab = st.tabs([
        "➕ 创建任务", "📋 任务列表", "✏️ 修改任务", "🗑️ 删除任务"
    ])

    with add_tab:
        with st.form("task_add", clear_on_submit=True):
            title = st.text_input("任务名称 *")
            desc = st.text_area("任务描述")
            x, y = st.columns(2)

            with x:
                dept = st.selectbox("所属部门 *", list(dept_options))
                assignee = st.selectbox("负责人", list(employee_options))
                priority = st.selectbox("优先级", priorities, index=1)

            with y:
                status = st.selectbox("任务状态", statuses)
                start = st.date_input("开始日期", value=date.today())
                due = st.date_input("截止日期", value=date.today())

            submit = st.form_submit_button("创建任务", type="primary")

        if submit:
            if not require_admin():
                pass
            else:
                ok, result = required_text(title, "任务名称", 200)
                date_ok, date_message = valid_date_range(start, due)

                if not ok:
                    st.error(result)
                elif not date_ok:
                    st.error(date_message)
                else:
                    data = dict(
                        task_title=result,
                        task_description=desc.strip() or None,
                        assigned_to=employee_options[assignee],
                        department_id=dept_options[dept],
                        priority=priority,
                        task_status=status,
                        start_date=start,
                        due_date=due,
                        completed_at=datetime.now() if status == "已完成" else None
                    )
                    try:
                        add_task(data)
                        show_success("创建任务成功")
                        st.rerun()
                    except Exception as exc:
                        show_error(exc)

    with view_tab:
        if tasks:
            df = display_df(tasks)
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.download_button(
                "下载任务 Excel",
                to_excel(df),
                "工作任务表.xlsx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        else:
            st.info("暂无任务数据。")

    with edit_tab:
        if tasks:
            options = {
                f"{x['task_title']}（编号：{x['task_id']}）": x
                for x in tasks
            }
            selected = st.selectbox(
                "选择任务", list(options), key="task_edit_select"
            )
            task = options[selected]

            current_dept = next(
                (k for k, v in dept_options.items() if v == task["department_id"]),
                list(dept_options)[0]
            )
            current_emp = next(
                (k for k, v in employee_options.items() if v == task["assigned_to"]),
                "暂不分配负责人"
            )

            with st.form("task_edit"):
                title = st.text_input(
                    "任务名称 *", value=task["task_title"] or ""
                )
                desc = st.text_area(
                    "任务描述", value=task["task_description"] or ""
                )
                x, y = st.columns(2)

                with x:
                    dept = st.selectbox(
                        "所属部门",
                        list(dept_options),
                        index=list(dept_options).index(current_dept)
                    )
                    assignee = st.selectbox(
                        "负责人",
                        list(employee_options),
                        index=list(employee_options).index(current_emp)
                    )
                    priority = st.selectbox(
                        "优先级",
                        priorities,
                        index=priorities.index(task["priority"])
                        if task["priority"] in priorities else 1
                    )

                with y:
                    status = st.selectbox(
                        "任务状态",
                        statuses,
                        index=statuses.index(task["task_status"])
                        if task["task_status"] in statuses else 0
                    )
                    start_value = task["start_date"] or date.today()
                    due_value = task["due_date"] or date.today()

                    if isinstance(start_value, datetime):
                        start_value = start_value.date()
                    if isinstance(due_value, datetime):
                        due_value = due_value.date()

                    start = st.date_input("开始日期", value=start_value)
                    due = st.date_input("截止日期", value=due_value)

                submit = st.form_submit_button("保存任务修改", type="primary")

            if submit:
                if not require_admin():
                    pass
                else:
                    ok, result = required_text(title, "任务名称", 200)
                    date_ok, date_message = valid_date_range(start, due)

                    if not ok:
                        st.error(result)
                    elif not date_ok:
                        st.error(date_message)
                    else:
                        data = dict(
                            task_title=result,
                            task_description=desc.strip() or None,
                            assigned_to=employee_options[assignee],
                            department_id=dept_options[dept],
                            priority=priority,
                            task_status=status,
                            start_date=start,
                            due_date=due,
                            completed_at=datetime.now() if status == "已完成" else None
                        )
                        try:
                            update_task(task["task_id"], data)
                            show_success("修改任务成功")
                            st.rerun()
                        except Exception as exc:
                            show_error(exc)
        else:
            st.info("暂无任务可修改。")

    with delete_tab:
        if tasks:
            options = {
                f"{x['task_title']}（编号：{x['task_id']}）": x
                for x in tasks
            }
            selected = st.selectbox(
                "选择要删除的任务",
                list(options),
                key="task_delete_select"
            )
            task = options[selected]
            confirm = st.checkbox("我确认删除该任务")

            if st.button("确认删除任务", type="primary", disabled=not confirm):
                if not require_admin():
                    pass
                else:
                    try:
                        delete_task(task["task_id"])
                        show_success("删除任务成功")
                        st.rerun()
                    except Exception as exc:
                        show_error(exc)
        else:
            st.info("暂无任务可删除。")


# -------------------- 数据报表 --------------------

def report_page():
    st.title("📊 数据报表中心")
    st.caption("员工、部门与任务数据汇总，支持 Excel 导出")

    try:
        departments = list_departments()
        employees = list_employees()
        tasks = list_tasks()
    except Exception as exc:
        show_error(exc)
        return

    reports = [
        ("员工报表", employees, "篝火企业员工报表.xlsx"),
        ("部门报表", departments, "篝火企业部门报表.xlsx"),
        ("任务报表", tasks, "篝火企业任务报表.xlsx")
    ]

    for title, rows, filename in reports:
        st.subheader(title)
        if rows:
            df = display_df(rows)
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.download_button(
                f"导出{title}",
                to_excel(df),
                filename,
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key=f"download_{filename}"
            )
        else:
            st.info(f"暂无{title}数据。")


# -------------------- 主程序入口 --------------------

def main():
    success_message = st.session_state.pop("_success_toast", None)
    if success_message:
        st.toast(success_message, icon="✅")

    st.sidebar.title("🔥 篝火企业数字化管理")
    st.sidebar.caption("篝火企业数据协同与运营分析平台")

    # 显示管理员登录区域
    render_admin_login()

    page = st.sidebar.radio(
        "系统导航",
        [
            "数据驾驶舱",
            "员工信息管理",
            "部门信息管理",
            "工作任务管理",
            "数据报表导出"
        ]
    )

    st.sidebar.divider()

    ok, message = test_connection()
    if not ok:
        st.sidebar.error("MySQL 未连接")
        st.error(message)
        st.info("请检查数据库连接配置。")
        return

    st.sidebar.success("数据库连接正常")

    if page == "数据驾驶舱":
        dashboard()
    elif page == "员工信息管理":
        employee_page()
    elif page == "部门信息管理":
        department_page()
    elif page == "工作任务管理":
        task_page()
    else:
        report_page()


if __name__ == "__main__":
    main()
