import re
from django.core.exceptions import ValidationError

_PERSIAN_ARABIC_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")


def normalize_phone(raw: str) -> str:
    cleaned = raw.translate(_PERSIAN_ARABIC_DIGITS)
    cleaned = re.sub(r"[\s\-()]+", "", cleaned)
    if cleaned.startswith("+98"):
        cleaned = "0" + cleaned[3:]
    elif cleaned.startswith("0098"):
        cleaned = "0" + cleaned[4:]
    if not re.fullmatch(r"09\d{9}|\+?\d{8,15}", cleaned):
        raise ValidationError("شماره تماس وارد شده معتبر نیست.")
    return cleaned