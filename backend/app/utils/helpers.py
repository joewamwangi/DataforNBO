import re
import json
from typing import Any, Dict, List, Optional
from datetime import datetime, date


def clean_phone(phone: str) -> str:
    phone = re.sub(r"[^\d+]", "", phone)
    if phone.startswith("0") and len(phone) >= 10:
        phone = "+254" + phone[1:]
    return phone


def extract_year_from_text(text: str) -> Optional[int]:
    years = re.findall(r"\b(19\d\d|20\d\d)\b", text)
    for y in years:
        year = int(y)
        if 1900 < year < 2030:
            return year
    return None


def parse_employee_range(text: str) -> tuple:
    pattern = r"(\d+)\s*[-–to]+\s*(\d+)"
    match = re.search(pattern, text)
    if match:
        return int(match.group(1)), int(match.group(2))
    single = re.search(r"(\d+)\s*\+?\s*(employees|staff|people|team)", text, re.I)
    if single:
        return int(single.group(1)), int(single.group(1)) * 2
    return None, None


def serialize_datetime(obj: Any) -> str:
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    return str(obj)


def truncate_text(text: str, max_length: int = 5000) -> str:
    if not text:
        return ""
    if len(text) > max_length:
        return text[:max_length] + "..."
    return text
