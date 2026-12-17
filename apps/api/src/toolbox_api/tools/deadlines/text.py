"""Text helpers."""

import unicodedata


def normalize_city(name: str) -> str:
    """Canonical form of a city name: trimmed, single-spaced, lowercase, no accents."""
    decomposed = unicodedata.normalize("NFKD", name)
    without_accents = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return " ".join(without_accents.split()).lower()
