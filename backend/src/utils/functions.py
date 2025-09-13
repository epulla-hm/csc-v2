import re
import math
from datetime import datetime, timedelta, date
from typing import Union, Optional

from src.utils import date_expressions
from src.utils.json import pretty, dig

import dateutil
import pytz


def safe_to_float(value) -> Optional[float]:
    # don't throw exception if value is not convertable to float
    if type(value) is str:
        value = value.replace(",", "")
    try:
        return float(value)
    except Exception:
        return None


def not_none(obj):
    return obj is not None and obj != "null"


def parse_date(date: str) -> Union[None, datetime]:
    for fmt in [
        "%Y-%m-%d",
        "%Y/%m/%d",
        "%d.%m.%Y",
        "%Y-%m-%d %H:%M:%S",
    ]:
        try:
            return datetime.strptime(date, fmt)
        except Exception:
            pass
    try:
        return dateutil.parser.isoparse(date)
    except Exception as e:
        pass

    return None


def to_money(amount) -> str:
    return "{:,.2f}".format(amount)


def contains(string, substring) -> Union[bool, str]:
    if len(str(substring).strip()) == 0:
        return f"Substring must not be blank"
    if str(substring) in str(string):
        return True
    if safe_to_float(substring) is not None:
        # we're looking to parse decimals with and without final zeroes
        # e.g. 745.1 and 745.10 are both valid
        if str(safe_to_float(substring)) in str(string):
            return True
    return f"{substring} does not match"


def in_list(value, l: list) -> Union[bool, str]:
    if value is None or value == None:
        return f"None is not a valid value"
    if l is None:
        return f"Expect a valid list"

    if value in l:
        return True
    if len(l) < 20:
        return f"{value} not in list {l}"
    else:
        return f"{value} not in list. List has {len(l)} items."


def not_in_list(value, l: list) -> Union[bool, str]:
    if in_list(value, l) == True:
        if len(l) < 20:
            return f"{value} is in list {l}"
        else:
            return f"{value} is in list. List has {len(l)} items."
    return True


def blank_as_none(a):
    if not_blank(a):
        return a
    return None


def eq(a, b) -> Union[bool, str]:
    if type(a) is str or type(b) is str:
        a = str(a)
        b = str(b)

    if a == b:
        return True
    else:
        return f"Expected {a} but got {b}"


# reference: https://stackoverflow.com/questions/5595425/what-is-the-best-way-to-compare-floats-for-almost-equality-in-python
def eq_with_threshold(a, b, threshold: float) -> Union[bool, str]:
    """
    Compare two numbers within a threshold
    """
    # try to convert to float
    try:
        a = float(a)
        b = float(b)
    except:
        return f"Expected {a} and {b} to be numeric"
    if math.isclose(a, b, abs_tol=threshold):
        return True
    else:
        return f"Expected {a} to be {b} ± {threshold}"


def neq(a, b) -> Union[bool, str]:
    if type(a) is str or type(b) is str:
        a = str(a)
        b = str(b)

    if a != b:
        return True
    else:
        return f"Expected {a} != {b}"


def lte(a, b) -> Union[bool, str]:
    _a, _b = safe_to_float(a), safe_to_float(b)
    if _a is None or _b is None:
        return f"Expected {a} and {b} to be numeric"

    if _a <= _b:
        return True
    else:
        return f"Expected {a} <= {b}"


def gte(a, b) -> Union[bool, str]:
    if type(a) is datetime and type(b) is datetime:
        # work-around for timezone comparison
        _a = a.timestamp()
        _b = b.timestamp()
    elif re.match(r"\d{4}-\d{2}-\d{2}", str(a)) and re.match(
        r"\d{4}-\d{2}-\d{2}", str(b)
    ):
        _a = a
        _b = b
    # elif parse_date(a) or parse_date(b):
    #     _a = parse_date(a)
    #     _b = parse_date(b)
    else:
        _a, _b = safe_to_float(a), safe_to_float(b)

    if _a is None or _b is None:
        return f"Expected {a} and {b} to be numeric"

    if _a >= _b:
        return True
    return f"Expected {a} >= {b}"


def gt(a, b) -> Union[bool, str]:
    _a, _b = safe_to_float(a), safe_to_float(b)
    if _a is None or _b is None:
        return f"Expected {a} and {b} to be numeric"

    if _a > _b:
        return True
    return f"Expected {a} > {b}"


def lt(a, b) -> Union[bool, str]:
    try:
        a = float(a)
        b = float(b)
    except:
        return f"Expected {a} and {b} to be numeric"

    if a is None:
        return f"Value is none"
    if a < b:
        return True
    return f"Expected {a} < {b}"


def any(*args) -> Union[bool, str]:
    for arg in args:
        if arg and type(arg) is not str:
            return True
    return f"Expected at least one to be true: {args}"


def all_true(*args) -> Union[bool, str]:
    for arg in args:
        if not arg or type(arg) is str:
            return f"Expected all to be true: {args}"
    return True


def if_else(
    condition_result: Union[bool, str],
    true_result: Union[bool, str],
    false_result: Union[bool, str],
) -> Union[bool, str]:
    return true_result if condition_result is True else false_result


def days_ago(days: int) -> datetime:
    return datetime.now(tz=pytz.timezone("US/Pacific")) - timedelta(days=days)


def has_key(a, b) -> Union[bool, str]:
    if hasattr(a, b):
        return True
    return f"{b} is missing"


def empty(arr=None) -> Union[bool, str]:
    if arr is None:
        return True

    if len(arr) == 0:
        return True

    return f"Expected Empty Result. Got {pretty(arr)}"


def not_empty(arr) -> Union[bool, str]:
    # sometimes, LOS returns "null" instead of None
    if arr is None or arr == "null":
        return f"Value is None."
    if len(arr) == 0:
        return f"Value is Empty."
    return True


def is_business_day(value: Union[str, date]) -> Union[bool, str]:
    if isinstance(value, date):
        pass
    elif isinstance(value, str):
        value = date_expressions.parsing_date(value)
    if not date_expressions.is_company_holiday(value):
        return True
    return f"{value} is not a business day"


def next_business_days(days_offset: int, value: Union[str, date]) -> str:
    return date_expressions.next_business_days(days_offset, value)


def document_required(document_type: str, document_urls: dict) -> Union[bool, str]:
    if len(dig(document_urls, document_type) or []) == 0:
        return f"{document_type} is missing"
    return True


def coalesce(*arg):
    return next((a for a in arg if not_blank(a)), None)


def not_blank(value) -> bool:
    if type(value).__name__ == "NullObject":
        return False
    if value is None:
        return False
    if type(value) is str and len(value.strip()) == 0:
        return False
    if hasattr(value, "__len__") and len(value) == 0:
        return False
    # sometimes, LOS returns "null" instead of None
    if value == "null":
        return False
    return True


def is_blank(value) -> bool:
    return not not_blank(value)


def no_dash(s) -> str:
    if is_blank(s):
        return s
    return str(s).replace("-", "")


def capitalize_word(value):
    if value is None:
        return value
    return value.title().replace("_", " ")


# Specialized functions
def does_address_line_2_not_repeat_line_1(line1: str, line2: str):
    if line1 is None or line2 is None:
        return True
    preprocess = lambda line: re.sub(r"[^a-z0-9 ]", "", line.lower())
    _line1 = preprocess(line1)
    _line2 = preprocess(line2)
    line2_words_to_check = _line2.split(" ")
    # Below regex switches numbers and letters, ie "23c" -> "c23"
    # Useful for addresses like "Apartment 23C" / "Apartment C23"
    line2_with_apartment_numbers_rearranged = re.sub(
        r"\b([0-9]+)([a-z]+)|([a-z]+)([0-9]+)\b", r"\2\4\1\3", _line2
    )
    line2_words_to_check = set(
        line2_words_to_check + line2_with_apartment_numbers_rearranged.split(" ")
    )
    if "apartment" in line2_words_to_check:
        line2_words_to_check.add("apt")
    line1_words = set(
        _line1.split(" ")[1:]
    )  # Ignores 1st word, which should be the street number
    matching_words = line1_words.intersection(line2_words_to_check)
    if len(matching_words) == 0:
        return True
    return f"Address Line 1 `{line1}` and Address Line 2 `{line2}` share the repeated terms `{' '.join(matching_words)}`"


# ref: https://medium.com/thefloatingpoint/pythons-round-function-doesn-t-do-what-you-think-71765cfa86a8
def normal_round(num, ndigits=0):
    """
    Rounds a float to the specified number of decimal places.
    num: the value to round
    ndigits: the number of digits to round to
    """
    if ndigits == 0:
        return int(num + 0.5)
    else:
        digit_value = 10**ndigits
        return int(num * digit_value + 0.5) / digit_value


def convert_months_to_years(months):
    if months is None or months == "":
        return ""
    if type(months) == str:
        months = float(months)
    return months / 12
