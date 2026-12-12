import re

EMAIL_PATTERN = re.compile(
    r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@"
    r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$"
)

def required_text(value, field_name, max_length=None):
    value = (value or "").strip()
    if not value:
        return False, f"{field_name}不能为空。"
    if max_length and len(value) > max_length:
        return False, f"{field_name}不能超过{max_length}个字符。"
    return True, value

def valid_phone(phone):
    phone = (phone or "").strip()
    if not re.fullmatch(r"\d{11}", phone):
        return False, "手机号码必须为11位数字。"
    return True, phone

def valid_email(email):
    email = (email or "").strip()
    if not EMAIL_PATTERN.fullmatch(email):
        return False, "邮箱格式不正确，例如：zhangsan@example.com。"
    return True, email

def valid_date_range(start_date, due_date):
    if start_date and due_date and due_date < start_date:
        return False, "截止日期不能早于开始日期。"
    return True, ""
