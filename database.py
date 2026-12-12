
import pymysql

# 修改为你自己的 MySQL 密码
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "填写你自己的密码",
    "database": "enterprise_management",
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor,
    "autocommit": False,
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


# 单独运行 database.py 时执行测试
if __name__ == "__main__":
    success, message = test_connection()
    print(message)
