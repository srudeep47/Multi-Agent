from guardrails import validate_topic


def guard_agent(state: dict) -> dict:
    """Validates and sanitises the topic. Raises GuardrailViolation to block."""
    topic, flags = validate_topic(state["topic"])
    merged = sorted(set(state.get("guard_flags", []) + flags))
    return {"topic": topic, "guard_flags": merged}