"""Shared date, formatting, and calculation helpers."""
from datetime import datetime, timezone

from config.constants import (
    ACCEPTED_DATE_FORMATS,
    PERCENTAGE_MULTIPLIER,
    PERCENTAGE_PRECISION,
)


def utc_now():
    """Return the current timezone-aware UTC datetime."""
    return datetime.now(timezone.utc)


def normalize_utc(value):
    """Ensure a datetime object is timezone-aware in UTC."""
    if value is None:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def format_timestamp(value):
    """Format a datetime as an ISO-8601 UTC string, or return None."""
    if value is None:
        return None
    return normalize_utc(value).isoformat()


def calculate_percentage(part, total):
    """Calculate a rounded percentage safely without division by zero."""
    if total <= 0:
        return 0
    return round((part / total) * PERCENTAGE_MULTIPLIER, PERCENTAGE_PRECISION)


def parse_date(date_string):
    """Parse an ISO (YYYY-MM-DD) or Brazilian (DD/MM/YYYY) date string as UTC."""
    if not isinstance(date_string, str):
        return None
    cleaned = date_string.strip()
    for date_format in ACCEPTED_DATE_FORMATS:
        try:
            return datetime.strptime(cleaned, date_format).replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return None
