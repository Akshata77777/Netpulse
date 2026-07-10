"""Miscellaneous helper functions shared across services."""
import datetime as dt


def time_range_start(range_key: str) -> dt.datetime:
    """Translate a friendly range key into an absolute UTC start timestamp."""
    now = dt.datetime.utcnow()
    mapping = {
        "1h": dt.timedelta(hours=1),
        "24h": dt.timedelta(hours=24),
        "7d": dt.timedelta(days=7),
    }
    delta = mapping.get(range_key, dt.timedelta(hours=1))
    return now - delta


def bucket_size_for_range(range_key: str) -> dt.timedelta:
    """Return the bucket width to aggregate traffic-trend points for a given range."""
    mapping = {
        "1h": dt.timedelta(minutes=2),
        "24h": dt.timedelta(hours=1),
        "7d": dt.timedelta(hours=6),
    }
    return mapping.get(range_key, dt.timedelta(minutes=5))


def safe_div(numerator: float, denominator: float) -> float:
    return numerator / denominator if denominator else 0.0
