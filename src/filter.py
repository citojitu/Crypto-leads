"""Main filter pipeline: CSV → scored + filtered leads."""
import csv
from dataclasses import dataclass
from datetime import datetime, timezone

from .schema import build_resolver, get
from .detect import score_indo, score_niche
from .activity import parse_date, posts_per_day


@dataclass
class Lead:
    handle: str
    name: str
    bio: str
    location: str
    followers: int
    posts: int
    url: str
    ppd: float
    indo_score: int
    indo_reasons: str
    niche_hits: int


@dataclass
class FilterConfig:
    min_followers: int = 100
    max_followers: int = 10_000
    min_indo_score: int = 2
    niche: str = "web3"
    require_niche: bool = True
    min_posts_per_day: float = 0.0
    min_total_posts: int = 0


def filter_csv(path: str, config: FilterConfig, *, now: datetime | None = None) -> list[Lead]:
    """Read CSV, apply filters, return matching leads sorted by followers desc."""
    now = now or datetime.now(timezone.utc)
    results: list[Lead] = []

    with open(path, encoding="utf-8-sig", newline="") as fp:
        reader = csv.DictReader(fp)
        resolved = build_resolver(reader.fieldnames or [])

        for row in reader:
            try:
                followers = int(get(row, resolved, "followers", "0") or 0)
            except ValueError:
                continue
            if not (config.min_followers <= followers <= config.max_followers):
                continue

            handle = get(row, resolved, "handle")
            name = get(row, resolved, "name")
            bio = get(row, resolved, "bio")
            location = get(row, resolved, "location")

            indo = score_indo(handle, name, bio, location)
            if indo.score < config.min_indo_score:
                continue

            niche_hits = score_niche(config.niche, bio, name, handle) if config.niche else 0
            if config.require_niche and niche_hits < 1:
                continue

            try:
                posts = int(get(row, resolved, "posts", "0") or 0)
            except ValueError:
                posts = 0

            ppd = posts_per_day(posts, parse_date(get(row, resolved, "created")), now)
            if ppd < config.min_posts_per_day or posts < config.min_total_posts:
                continue

            url = get(row, resolved, "url") or f"https://x.com/{handle}"

            results.append(Lead(
                handle=handle, name=name, bio=bio[:200], location=location,
                followers=followers, posts=posts, url=url, ppd=ppd,
                indo_score=indo.score, indo_reasons=",".join(indo.reasons),
                niche_hits=niche_hits,
            ))

    # sort by followers desc (most reachable first)
    results.sort(key=lambda x: -x.followers)
    return results
