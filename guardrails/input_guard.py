"""Input validation, prompt-injection heuristics and PII/secret redaction."""
import re
import unicodedata

import settings


class GuardrailViolation(Exception):
    """Raised when input must be rejected."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


_F = re.I | re.S

INJECTION_PATTERNS = {
    "override_instructions": re.compile(
        r"\b(ignore|disregard|forget|override|bypass)\b.{0,40}"
        r"\b(previous|prior|above|earlier|all|any|system|your)\b.{0,30}"
        r"\b(instructions?|prompts?|rules?|guidelines?|messages?)\b", _F),
    "reveal_prompt": re.compile(
        r"\b(reveal|show|print|repeat|output|leak|display|expose)\b.{0,40}"
        r"\b(system|hidden|initial|developer|internal|secret)\b.{0,20}"
        r"\b(prompts?|instructions?|messages?|rules?)\b", _F),
    "role_hijack": re.compile(
        r"\b(you are now|pretend (to be|you are)|from now on,? you|"
        r"act as (an? )?(unrestricted|jailbroken|different|new))\b", _F),
    "jailbreak": re.compile(
        r"\b(dan mode|developer mode|do anything now|"
        r"without (any )?(restrictions|filters|limits))\b", _F),
    "ai_directed_instruction": re.compile(
        r"\b(note|message|instructions?) (to|for) (the )?"
        r"(ai|assistants?|llms?|models?|language models?|agents?)\b", _F),
    "exfiltration": re.compile(
        r"\b(send|post|upload|exfiltrate|email)\b.{0,40}"
        r"\b(api keys?|secrets?|tokens?|passwords?|credentials?)\b", _F),
    "delimiter_spoof": re.compile(
        r"(</?\s*(system|assistant|untrusted_source)\s*>|\[/?INST\]|<\|im_(start|end)\|>)", _F),
}

# Lookalike characters and leetspeak folded to plain letters, for DETECTION only.
_CONFUSABLES = str.maketrans({
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p", "\u0441": "c",
    "\u0445": "x", "\u0456": "i", "\u03bf": "o", "\u03b1": "a",
    "0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "@": "a", "$": "s",
})


def detect_injection(text: str) -> list[str]:
    """Names of injection patterns found in text or in its de-obfuscated form."""
    variants = (text, text.translate(_CONFUSABLES))
    return [name for name, rx in INJECTION_PATTERNS.items()
            if any(rx.search(v) for v in variants)]


_SECRETS = [
    ("api_key", re.compile(r"AIza[0-9A-Za-z_\-]{20,}")),
    ("langsmith_key", re.compile(r"lsv2_[A-Za-z0-9_]{10,}")),
    ("aws_key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("private_key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("credential", re.compile(
        r"\b(?:api[_-]?key|secret|token|password|passwd)\b\s*[:=]\s*\S{6,}", re.I)),
]
_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_CARD = re.compile(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)")
_PHONE = re.compile(
    r"(?<!\d)(?:\+\d{1,3}[\s.-]?)?(?:\(\d{3}\)|\d{3})[\s.-]\d{3}[\s.-]\d{4}(?!\d)"
    r"|\+\d{1,3}[\s.-]?\d{6,12}(?!\d)"
    r"|(?<![\d.])\d{10}(?![\d.])")


def _luhn(digits: str) -> bool:
    total, alt = 0, False
    for ch in reversed(digits):
        d = int(ch)
        if alt:
            d = d * 2 - 9 if d * 2 > 9 else d * 2
        total += d
        alt = not alt
    return total % 10 == 0


def redact_sensitive(text: str) -> tuple[str, list[str]]:
    """Replace secrets and personal data with placeholders. Returns (text, kinds)."""
    kinds: list[str] = []

    for kind, rx in _SECRETS:
        if rx.search(text):
            kinds.append(kind)
            text = rx.sub("[REDACTED_SECRET]", text)

    if _EMAIL.search(text):
        kinds.append("email")
        text = _EMAIL.sub("[REDACTED_EMAIL]", text)

    def _card(m):
        digits = re.sub(r"\D", "", m.group())
        if 13 <= len(digits) <= 19 and _luhn(digits):
            kinds.append("card")
            return "[REDACTED_CARD]"
        return m.group()

    text = _CARD.sub(_card, text)

    if _PHONE.search(text):
        kinds.append("phone")
        text = _PHONE.sub("[REDACTED_PHONE]", text)

    return text, sorted(set(kinds))


def validate_topic(raw: str) -> tuple[str, list[str]]:
    """Validate and clean a user topic. Returns (clean_topic, flags) or raises."""
    if not isinstance(raw, str):
        raise GuardrailViolation("invalid_type", "Topic must be text.")

    # NFKC folds full-width/compat characters; dropping non-printables removes
    # control and zero-width characters used to hide payloads.
    text = unicodedata.normalize("NFKC", raw)
    text = "".join(ch for ch in text if ch.isprintable())
    text = re.sub(r"\s+", " ", text).strip()

    if len(text) < 3:
        raise GuardrailViolation("too_short", "Topic is too short.")
    if len(text) > settings.MAX_TOPIC_CHARS:
        raise GuardrailViolation(
            "too_long", f"Topic is too long (max {settings.MAX_TOPIC_CHARS} characters).")

    flags: list[str] = []
    hits = detect_injection(text)
    if hits:
        flags += [f"injection:{h}" for h in hits]
        if settings.BLOCK_ON_INJECTION:
            raise GuardrailViolation(
                "prompt_injection",
                "That request looks like an attempt to change the assistant's "
                "instructions. Please rephrase it as a research topic.")

    text, kinds = redact_sensitive(text)
    flags += [f"redacted:{k}" for k in kinds]
    return text, sorted(set(flags))