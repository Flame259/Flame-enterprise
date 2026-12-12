
import pymysql
import streamlit as st
from pathlib import Path


# 项目根目录
BASE_DIR = Path(__file__).resolve().parent

# 从 Streamlit Secrets 读取云数据库配置
DB_CONFIG = {
    "host": st.secrets["DB_HOST"],
    "port": int(st.secrets["DB_PORT"]),
    "user": st.secrets["DB_USER"],
    "password": st.secrets["DB_PASSWORD"],
    "database": st.secrets["DB_NAME"],
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor,
    "autocommit": False,

    # TiDB TLS 证书验证
    "ssl_ca": str(BASE_DIR / "tidb-ca.pem"),
    "ssl_verify_cert": True,
    "ssl_verify_identity": True,
}


def get_connection():
    return pymysql.connect(**DB_CONFIG)


def test_connection():
    conn = None

    try:
        conn = get_connection()

        with conn.cursor() as cursor:
            cursor.execute("SELECT DATABASE() AS db_name")
            row = cursor.fetchone()

        return True, f"数据库连接成功：{row['db_name']}"

    except Exception as exc:
        return False, f"数据库连接失败：{exc}"

    finally:
        if conn:
            conn.close()
