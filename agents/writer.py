<<<<<<< HEAD
from llm import get_llm
from langsmith import traceable
from llm import get_llm, text_of

@traceable(name="writer_agent", run_type="chain", tags=["agent", "writer"])
def writer_agent(state: dict) -> dict:
    llm = get_llm(temperature=0.5)
    revision = state.get("revision_count", 0)

    if state.get("feedback") and state.get("draft"):
        prompt = (
            "Revise the report below. Apply ONLY the reviewer's feedback and "
            "leave everything else unchanged.\n\n"
            f"## Feedback\n{state['feedback']}\n\n"
            f"## Current draft\n{state['draft']}\n\n"
            f"## Research notes (for reference)\n{state['research_notes']}"
        )
        revision += 1
    else:
        prompt = (
            f"Write a clear, well-structured markdown report on: {state['topic']}\n"
            "Use headings, be factual, use only the research notes, and end with a "
            "Sources section.\n\n"
            f"## Research notes\n{state['research_notes']}"
        )

    draft = text_of(llm.invoke(prompt))
    return {"draft": draft, "revision_count": revision}
=======
from langchain_core.messages import HumanMessage, SystemMessage
from guardrails import sanitize_output, system_prompt, wrap_untrusted
from llm import get_llm, text_of
from langsmith import traceable

@traceable(name="writer_agent", run_type="chain", tags=["agent", "writer"])

def writer_agent(state: dict) -> dict:
    llm = get_llm(temperature=0.5)
    revision = state.get("revision_count", 0)
    notes = wrap_untrusted(state["research_notes"])
    system = SystemMessage(content=system_prompt(
        "Writer: produce a factual markdown report using ONLY the research notes. "
        "Use headings and end with a Sources section listing URLs from the notes."))

    if state.get("feedback") and state.get("draft"):
        user = (
            "Revise the report. Apply ONLY the reviewer's feedback and leave everything "
            "else unchanged.\n\n"
            f"<feedback>{state['feedback']}</feedback>\n\n"
            f"<current_draft>\n{state['draft']}\n</current_draft>\n\n{notes}"
        )
        revision += 1
    else:
        user = f"Write a report on: {state['topic']}\n\n{notes}"

    raw = text_of(llm.invoke([system, HumanMessage(content=user)]))
    if not raw.strip():
        raise RuntimeError("Model returned no content (possibly blocked by the safety filter)")

    draft, out_flags = sanitize_output(raw, state["research_notes"])
    flags = sorted(set(state.get("guard_flags", []) + out_flags))
    return {"draft": draft, "revision_count": revision, "guard_flags": flags}
>>>>>>> 4b00f85 (Second Commit)
