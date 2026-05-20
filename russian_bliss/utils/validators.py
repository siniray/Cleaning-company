import re
from datetime import datetime

def validate_phone(phone: str) -> bool:
    return bool(re.match(r'^\+?[0-9\s\-()]{7,18}$', phone))

def validate_email(email: str) -> bool:
    if not email: return True
    return bool(re.match(r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$', email))

def validate_date(date_str: str) -> bool:
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False

def validate_time(time_str: str) -> bool:
    try:
        datetime.strptime(time_str, "%H:%M")
        return True
    except ValueError:
        return False