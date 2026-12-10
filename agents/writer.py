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