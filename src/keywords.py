"""Keyword list loader. Reads plain-text files from data/."""
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _load_text_list(path: Path) -> list[str]:
    """Load whitespace-separated keyword list, skipping comments + blanks."""
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        out.append(line.lower())
    return out


def load_locations() -> list[str]:
    return _load_text_list(DATA_DIR / "region_indo_locations.txt")


def load_language() -> list[str]:
    return _load_text_list(DATA_DIR / "region_indo_language.txt")


def load_names() -> list[str]:
    return _load_text_list(DATA_DIR / "region_indo_names.txt")


def load_niche(niche: str) -> list[str]:
    """Load niche keywords from data/niches/<niche>.txt"""
    return _load_text_list(DATA_DIR / "niches" / f"{niche}.txt")
