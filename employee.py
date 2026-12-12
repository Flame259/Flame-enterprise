
import re
from database import get_connection


def input_required(prompt):
    while True:
        value = input(prompt).strip()

        if not value:
            print("输入不能为空，请重新输入！")
            continue

        return value


def validate_phone(phone):
    return re.fullmatch(r"\d{11}", phone) is not None


if __name__ == "__main__":
    print("员工管理模块启动成功！")

    name = input_required("请输入员工姓名：")

    while True:
        phone = input("请输入11位手机号：").strip()

        if validate_phone(phone):
            break

        print("手机号格式错误，请重新输入！")

    print("员工信息验证成功！")
    print("姓名：", name)
    print("手机号：", phone)

