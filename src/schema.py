"""CSV schema auto-detection. Maps various scraper outputs to canonical fields."""

# Canonical field → list of column-name aliases (case-insensitive)
ALIASES = {
    "handle":   ["username", "handle", "user_name", "screen_name"],
    "name":     ["name", "display_name"],
    "bio":      ["bio", "biography", "description"],
    "location": ["location"],
    "followers":["followers count", "followerscount", "number of followers", "followers_count"],
    "posts":    ["posts count", "postcount", "number of tweets", "tweets_count", "post count"],
    "url":      ["url", "userpageurl", "user homepage", "profile_url"],
    "created":  ["created at", "accountcreatedate", "accountcreationdate", "created_at", "creation time"],
}


def build_resolver(header: list[str]):
    """Return a dict mapping canonical field → actual header column name (or None)."""
    lower_header = {h.strip().lstrip("﻿").lower(): h for h in header}
    resolved = {}
    for canonical, aliases in ALIASES.items():
        resolved[canonical] = None
        for alias in aliases:
            if alias in lower_header:
                resolved[canonical] = lower_header[alias]
                break
    return resolved


def get(row: dict, resolved: dict, field: str, default: str = "") -> str:
    """Safe getter via canonical field name."""
    col = resolved.get(field)
    if not col:
        return default
    val = row.get(col)
    if val is None:
        return default
    return str(val).strip()
