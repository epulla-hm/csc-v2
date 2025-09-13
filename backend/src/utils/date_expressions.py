from typing import Union
from datetime import timedelta, datetime, date

from src.config.holidays import load_holidays


def next_business_days(days_offset: int, today: str = None) -> str:
    today = today if today is not None else today_iso()
    if days_offset > 0:
        return add_business_days(today, days_offset)
    else:
        return subtract_business_days(today, abs(days_offset))


def add_business_days(business_date: Union[str, date, datetime], days_to_add: int):
    """
    :param business_date: datetime type
    :param days_to_add: number of days to add
    """
    business_date = parsing_date(business_date)
    holidays_dates = load_holidays()
    while days_to_add > 0:
        business_date = business_date + timedelta(days=1)
        if (
            business_date.date().isoformat() not in holidays_dates
            and business_date.date().isoweekday() < 6
        ):
            days_to_add -= 1
    return business_date.date().isoformat()


def subtract_business_days(
    business_date: Union[str, date, datetime], days_to_subtract: int
):
    """
    :param business_date: datetime type
    :param days_to_add: number of days to subtract
    """
    business_date = parsing_date(business_date)
    holidays_dates = load_holidays()
    while days_to_subtract > 0:
        business_date = business_date + timedelta(days=-1)
        if (
            business_date.date().isoformat() not in holidays_dates
            and business_date.date().isoweekday() < 6
        ):
            days_to_subtract -= 1

    return business_date.date().isoformat()


def is_company_holiday(business_date: Union[date, datetime]) -> bool:
    """
    :param business_date: datetime type
    """
    holidays_dates = load_holidays()
    if isinstance(business_date, datetime):
        business_date = business_date.date()
        # business_date_str = business_date.date().isoformat()
    business_date_str = business_date.isoformat()
    return business_date_str in holidays_dates or business_date.isoweekday() > 5


def parsing_date(text: Union[str, date, datetime]) -> datetime:
    if isinstance(text, datetime):
        return text
    if isinstance(text, date):
        return datetime(
            year=text.year,
            month=text.month,
            day=text.day,
        )
    for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M:%S.%f"):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            pass
    raise ValueError("no valid date format found")
