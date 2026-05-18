"""Region + niche signal scoring."""
import re
from dataclasses import dataclass, field
from .keywords import load_locations, load_language, load_names, load_niche


_LOCATIONS = None
_LANGUAGE = None
_NAMES = None
_NICHE_CACHE: dict[str, list[str]] = {}


def _locations():
    global _LOCATIONS
    if _LOCATIONS is None:
        _LOCATIONS = load_locations()
    return _LOCATIONS


def _language():
    global _LANGUAGE
    if _LANGUAGE is None:
        _LANGUAGE = load_language()
    return _LANGUAGE


def _names():
    global _NAMES
    if _NAMES is None:
        _NAMES = load_names()
    return _NAMES


def _niche(niche: str):
    if niche not in _NICHE_CACHE:
        _NICHE_CACHE[niche] = load_niche(niche)
    return _NICHE_CACHE[niche]


@dataclass
class IndoSignal:
    score: int = 0
    reasons: list[str] = field(default_factory=list)


def score_indo(handle: str, name: str, bio: str, location: str) -> IndoSignal:
    """Multi-signal Indo detection. Returns score (0-7) + matched reason tags."""
    loc = (location or "").lower()
    bio = (bio or "").lower()
    name = (name or "").lower()
    handle = (handle or "").lower()

    sig = IndoSignal()

    # Location keyword: strongest signal
    if any(kw in loc for kw in _locations()):
        sig.score += 3
        sig.reasons.append("loc")

    # Language particles in bio (need word boundary via space padding)
    padded = " " + bio + " "
    lang_hits = sum(1 for kw in _language() if f" {kw} " in padded)
    if lang_hits >= 2:
        sig.score += 2
        sig.reasons.append(f"lang×{lang_hits}")
    elif lang_hits == 1:
        sig.score += 1
        sig.reasons.append("lang×1")

    # Indo name in Display Name field
    name_words = set(re.findall(r"[a-z]+", name))
    if name_words & set(_names()):
        sig.score += 2
        sig.reasons.append("name")

    # Indo name in handle
    handle_words = set(re.findall(r"[a-z]+", handle))
    if handle_words & set(_names()):
        sig.score += 1
        sig.reasons.append("handle")

    return sig


def score_niche(niche: str, bio: str, name: str, handle: str) -> int:
    """Count niche keyword hits across bio + name + handle."""
    blob = f" {(bio or '').lower()} {(name or '').lower()} {(handle or '').lower()} "
    return sum(1 for kw in _niche(niche) if kw in blob)
