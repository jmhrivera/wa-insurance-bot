from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from typing import Optional
import re

def to_tz(dt: datetime, tz: str) -> datetime:
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=ZoneInfo("UTC"))
    return dt.astimezone(ZoneInfo(tz))

def fmt_human(dt: datetime, tz: str = "America/Merida") -> str:
    dt_local = to_tz(dt, tz)
    # Example: vie 13-sep 10:00 AM
    return dt_local.strftime("%a %d-%b %I:%M %p")

def minutes_before(dt: datetime, minutes: int) -> datetime:
    return dt - timedelta(minutes=minutes)

def one_day_before(dt: datetime) -> datetime:
    return dt - timedelta(days=1)

regex_condition = re.compile(r"^\s*Cita\s*:\s*\(([^)]+)\)\s*$", re.IGNORECASE)

def extract_name_from_summary(summary: str) -> str | None:
    """
    Returns:
        The extracted name inside parentheses (e.g. "John Doe").
        Returns None if the summary does not match the pattern.
    """
    if not summary:
        return None
    match = regex_condition.match(summary.strip())
    if not match:
        return None
    return match.group(1).strip()