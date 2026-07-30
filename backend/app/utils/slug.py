import re
import unicodedata


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^\w\s-]", "", text.lower())
    text = re.sub(r"[\s_-]+", "-", text).strip("-")
    return text or "organisation"


async def unique_slug(base: str, exists) -> str:
    slug = slugify(base)
    candidate = slug
    counter = 1
    while await exists(candidate):
        counter += 1
        candidate = f"{slug}-{counter}"
    return candidate
