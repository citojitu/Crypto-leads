"""Activity scoring — proxy for whether a user is currently active.

Since CSVs rarely have last-tweet-timestamp, we approximate via
posts-per-day average since account creation. High average → likely
still posting recently.
"""
from datetime import datetime, timezone

_DATE_FORMATS = [
    "%b %d, %Y %I:%M %p",         # "Dec 13, 2023 4:32 AM"
    "%m/%d/%Y, %I:%M:%S %p",      # "4/19/2024, 1:03:19 PM"
    "%Y-%m-%dT%H:%M:%S.%fZ",      # ISO with ms
    "%Y-%m-%dT%H:%M:%SZ",         # ISO
    "%a %b %d %H:%M:%S +0000 %Y", # Twitter classic
    "%d/%m/%Y",                   # EU date
    "%Y-%m-%d",                   # plain
]


def parse_date(s: str | None) -> datetime | None:
    if not s:
        return None
    s = s.strip().strip('"')
    for fmt in _DATE_FORMATS:
        try:
            d = datetime.strptime(s, fmt)
            if d.tzinfo is None:
                d = d.replace(tzinfo=timezone.utc)
            return d
        except ValueError:
            continue
    return None


def posts_per_day(posts: int, created: datetime | None, now: datetime | None = None) -> float:
    """Average posts per day since account creation. Returns 0 if can't determine."""
    if not created or posts <= 0:
        return 0.0
    now = now or datetime.now(timezone.utc)
    days = max(1, (now - created).days)
    return posts / days
