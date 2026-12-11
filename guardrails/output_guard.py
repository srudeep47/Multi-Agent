"""Output sanitising: leakage, insecure markup, grounding, sensitive data."""
import re

import settings
from .input_guard import redact_sensitive

_HTML = re.compile(r"</?[a-zA-Z][^>\n]*>")
_IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
_MD_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)[^)]*\)")
_URL = re.compile(r"https?://[^\s)\]>\"'<]+", re.I)
_RULES_MARKER = "SECURITY RULES (highest priority"


def _norm(url: str) -> str:
    return url.rstrip(".,;:)/").lower()


def sanitize_output(draft: str, notes: str) -> tuple[str, list[str]]:
    flags: list[str] = []
    text = draft or ""

    # 1. System-prompt leakage (canary + rules text)
    if settings.CANARY_TOKEN in text or _RULES_MARKER in text:
        flags.append("leak:system_prompt")
        text = text.replace(settings.CANARY_TOKEN, "[removed]")

    # 2. Raw HTML (script, iframe, event handlers ...)
    if _HTML.search(text):
        flags.append("output:html_removed")
        text = _HTML.sub("", text)

    # 3. Images (remote fetch = tracking / data exfiltration channel)
    if _IMAGE.search(text):
        flags.append("output:image_removed")
        text = _IMAGE.sub("[image removed]", text)

    # 4. Links: only http(s) and only URLs that appear in the research notes
    allowed = {_norm(u) for u in _URL.findall(notes or "")}

    def _link(m):
        title, url = m.group(1), m.group(2)
        if not re.match(r"https?://", url, re.I):
            flags.append("output:unsafe_link_removed")
            return title
        if _norm(url) not in allowed:
            flags.append("grounding:ungrounded_url")
            return f"{title} (unverified source)"
        return m.group(0)

    text = _MD_LINK.sub(_link, text)

    def _bare(m):
        if _norm(m.group(0)) in allowed:
            return m.group(0)
        flags.append("grounding:ungrounded_url")
        return "[unverified link removed]"

    text = _URL.sub(_bare, text)

    if allowed and "http" not in text.lower():
        flags.append("grounding:no_citations")

    # 5. Secrets and personal data
    text, kinds = redact_sensitive(text)
    flags += [f"redacted:{k}" for k in kinds]

    return text, sorted(set(flags))


_REVIEW_PREFIXES = {"leak", "injection", "indirect_injection", "grounding", "output"}


def requires_review(flags: list[str]) -> bool:
    return any(f.split(":")[0] in _REVIEW_PREFIXES for f in flags)