import re

_NAME_RE = re.compile(r"^[A-Za-z\u0600-\u06FF\u200c ]{2,40}$")
_PHONE_RE = re.compile(r"^09\d{9}$")
_DATE_RE = re.compile(r"^(\d{4})/(\d{2})/(\d{2})$")


def validate_name(value, label):
    value = value.strip()
    if not value:
        return f"{label} را وارد کنید."
    if not _NAME_RE.match(value):
        return f"{label} باید فقط شامل حروف (۲ تا ۴۰ حرف) باشد."
    return None


def validate_national_id(code):
    """بررسی کد ملی ایران (۱۰ رقم + الگوریتم رقم کنترل)"""
    if not code.isdigit() or len(code) != 10:
        return "کد ملی باید ۱۰ رقم باشد."
    if len(set(code)) == 1:
        return "کد ملی نامعتبر است."
    total = sum(int(code[i]) * (10 - i) for i in range(9))
    r = total % 11
    check = int(code[9])
    ok = (r < 2 and check == r) or (r >= 2 and check == 11 - r)
    return None if ok else "کد ملی نامعتبر است."


def validate_phone(phone):
    if not _PHONE_RE.match(phone):
        return "شماره تلفن باید ۱۱ رقم و با 09 شروع شود."
    return None


def validate_jalali_date(date_str):
    """فرمت YYYY/MM/DD شمسی"""
    m = _DATE_RE.match(date_str)
    if not m:
        return "فرمت تاریخ نادرست است."
    y, mo, d = map(int, m.groups())
    if not 1 <= mo <= 12:
        return "ماه نامعتبر است."
    max_day = 31 if mo <= 6 else 30
    if not 1 <= d <= max_day:
        return "روز نامعتبر است."
    return None


def validate_seats(seats):
    if not isinstance(seats, int) or not 1 <= seats <= 9:
        return "تعداد مسافر باید بین ۱ تا ۹ باشد."
    return None


def validate_passenger(p):
    """همه‌ی مشخصات مسافر را بررسی می‌کند؛ اولین خطا را برمی‌گرداند."""
    return (validate_name(p["first_name"], "نام")
            or validate_name(p["last_name"], "نام خانوادگی")
            or validate_national_id(p["national_id"])
            or validate_phone(p["phone"]))