import html
import re

_TAG_RE = re.compile(r"<[^>]+>")


def sanitize_comment_content(content: str) -> str:
    """Strip HTML tags and escape remaining text for safe display."""
    stripped = _TAG_RE.sub("", content).strip()
    return html.escape(stripped)
