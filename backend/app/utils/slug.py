import re


def slugify(text: str) -> str:
    """Convert a string into a URL-safe lowercase slug."""
    cleaned = text.strip().lower()
    cleaned = re.sub(r"[^a-z0-9\s-]", "", cleaned)
    cleaned = re.sub(r"[\s_-]+", "-", cleaned)
    return cleaned.strip("-")
