from .input_guard import GuardrailViolation, redact_sensitive, validate_topic
from .output_guard import requires_review, sanitize_output
from .untrusted import clean_snippet, wrap_untrusted
from .audit import audit, topic_fingerprint
from .prompts import system_prompt

AI_DISCLAIMER = (
    "AI-generated content. Sources were gathered automatically from the web and "
    "may be incomplete or wrong. Verify important claims before relying on them."
)