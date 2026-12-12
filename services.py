
import streamlit as st

from database import get_connection


def fetch_all(sql, params=None):
    """查询多条数据。"""
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql, params or ())
            return cursor.fetchall()
    finally:
        conn.close()


def fetch_one(sql, params=None):
    """查询单条数据。"""
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql, params or ())
            return cursor.fetchone()
    finally:
        conn.close()


def execute_write(sql, params=None):
    """
    统一数据库写入入口。
    只有管理员登录后，才允许执行 INSERT、UPDATE、DELETE。
    """
    if not st.session_state.get("_is_admin", False):
        raise PermissionError(
            "当前为访客模式，暂无修改权限，请管理员登录后再操作。"
        )

    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            affected = cursor.execute(sql, params or ())
        conn.commit()
        return affected
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# ==================== 部门管理 ====================

def list_departments():
    return fetch_all("""
        SELECT department_id, department_name, description, created_at
        FROM departments
        ORDER BY department_id
    """)


def add_department(name, description):
    return execute_write(
        """
        INSERT INTO departments (department_name, description)
        VALUES (%s, %s)
        """,
        (name, description or None)
    )


def update_department(dep_id, name, description):
    return execute_write(
        """
        UPDATE departments
        SET department_name=%s, description=%s
        WHERE department_id=%s
        """,
        (name, description or None, dep_id)
    )


def delete_department(dep_id):
    return execute_write(
        "DELETE FROM departments WHERE department_id=%s",
        (dep_id,)
    )


# ==================== 员工管理 ====================

def list_employees():
    return fetch_all("""
        SELECT
            e.employee_id,
            e.employee_name,
            e.gender,
            e.phone,
            e.email,
            e.department_id,
            d.department_name,
            e.position,
            e.hire_date,
            e.status,
            e.created_at
        FROM employees e
        LEFT JOIN departments d
            ON e.department_id=d.department_id
        ORDER BY e.employee_id DESC
    """)


def add_employee(d):
    return execute_write(
        """
        INSERT INTO employees
        (
            employee_name,
            gender,
            phone,
            email,
            department_id,
            position,
            hire_date,
            status
        )
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
        """,
        (
            d["employee_name"],
            d["gender"],
            d["phone"],
            d["email"],
            d["department_id"],
            d["position"],
            d["hire_date"],
            d["status"]
        )
    )


def update_employee(emp_id, d):
    return execute_write(
        """
        UPDATE employees
        SET
            employee_name=%s,
            gender=%s,
            phone=%s,
            email=%s,
            department_id=%s,
            position=%s,
            hire_date=%s,
            status=%s
        WHERE employee_id=%s
        """,
        (
            d["employee_name"],
            d["gender"],
            d["phone"],
            d["email"],
            d["department_id"],
            d["position"],
            d["hire_date"],
            d["status"],
            emp_id
        )
    )


def delete_employee(emp_id):
    return execute_write(
        "DELETE FROM employees WHERE employee_id=%s",
        (emp_id,)
    )


def email_exists(email, exclude_id=None):
    if exclude_id is None:
        row = fetch_one(
            "SELECT employee_id FROM employees WHERE email=%s",
            (email,)
        )
    else:
        row = fetch_one(
            """
            SELECT employee_id
            FROM employees
            WHERE email=%s AND employee_id<>%s
            """,
            (email, exclude_id)
        )

    return row is not None


# ==================== 任务管理 ====================

def list_tasks():
    return fetch_all("""
        SELECT
            t.task_id,
            t.task_title,
            t.task_description,
            t.assigned_to,
            e.employee_name,
            t.department_id,
            d.department_name,
            t.priority,
            t.task_status,
            t.start_date,
            t.due_date,
            t.completed_at,
            t.created_at
        FROM tasks t
        LEFT JOIN employees e
            ON t.assigned_to=e.employee_id
        LEFT JOIN departments d
            ON t.department_id=d.department_id
        ORDER BY t.task_id DESC
    """)


def add_task(d):
    return execute_write(
        """
        INSERT INTO tasks
        (
            task_title,
            task_description,
            assigned_to,
            department_id,
            priority,
            task_status,
            start_date,
            due_date,
            completed_at
        )
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """,
        (
            d["task_title"],
            d["task_description"],
            d["assigned_to"],
            d["department_id"],
            d["priority"],
            d["task_status"],
            d["start_date"],
            d["due_date"],
            d["completed_at"]
        )
    )


def update_task(task_id, d):
    return execute_write(
        """
        UPDATE tasks
        SET
            task_title=%s,
            task_description=%s,
            assigned_to=%s,
            department_id=%s,
            priority=%s,
            task_status=%s,
            start_date=%s,
            due_date=%s,
            completed_at=%s
        WHERE task_id=%s
        """,
        (
            d["task_title"],
            d["task_description"],
            d["assigned_to"],
            d["department_id"],
            d["priority"],
            d["task_status"],
            d["start_date"],
            d["due_date"],
            d["completed_at"],
            task_id
        )
    )


def delete_task(task_id):
    return execute_write(
        "DELETE FROM tasks WHERE task_id=%s",
        (task_id,)
    )


# ==================== 驾驶舱统计 ====================

def dashboard_summary():
    return {
        "employees": fetch_one(
            "SELECT COUNT(*) AS n FROM employees"
        )["n"],

        "departments": fetch_one(
            "SELECT COUNT(*) AS n FROM departments"
        )["n"],

        "tasks": fetch_one(
            "SELECT COUNT(*) AS n FROM tasks"
        )["n"],

        "completed": fetch_one(
            "SELECT COUNT(*) AS n FROM tasks WHERE task_status='已完成'"
        )["n"]
    }
