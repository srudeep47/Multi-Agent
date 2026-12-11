<<<<<<< HEAD
from llm import get_llm
from tools.search import web_search
import settings
from langsmith import traceable
from llm import get_llm, text_of

@traceable(name="researcher_agent", run_type="chain", tags=["agent", "researcher"])
def researcher_agent(state: dict) -> dict:
    # Searches are free (no LLM calls)
    blocks = []
    for q in state["sub_questions"]:
        hits = web_search(q, max_results=settings.SEARCH_RESULTS_PER_QUESTION)
        text = "\n".join(f"- {h['title']} ({h['href']}): {h['body']}" for h in hits)
        blocks.append(f"### Question: {q}\n{text}")
    raw = "\n\n".join(blocks)

    # ONE LLM call to condense everything
    llm = get_llm(temperature=0.1)
    notes = text_of(llm.invoke(
        "You are a research analyst. From the search results below, write concise "
        "notes answering each question. Keep source URLs next to the facts they "
        "support. Do not invent facts that are not in the results.\n\n" + raw
    ))
    return {"research_notes": notes}
=======
from langchain_core.messages import HumanMessage, SystemMessage

from guardrails import clean_snippet, system_prompt, wrap_untrusted
from llm import get_llm, text_of
from tools.search import web_search
import settings
from langsmith import traceable


@traceable(name="researcher_agent", run_type="chain", tags=["agent", "researcher"])



def researcher_agent(state: dict) -> dict:
    flags = list(state.get("guard_flags", []))
    blocks = []

    for q in state["sub_questions"]:
        hits = web_search(q, max_results=settings.SEARCH_RESULTS_PER_QUESTION)
        lines = []
        for h in hits:
            if not h["href"].startswith(("http://", "https://")):
                continue  # only real web sources
            body, bad_body = clean_snippet(h["body"], 500)
            title, bad_title = clean_snippet(h["title"], 120)
            if bad_body or bad_title:
                flags.append("indirect_injection:removed_from_search_result")
            lines.append(f"- {title} ({h['href']}): {body}")
        blocks.append(f"### Question: {q}\n" + ("\n".join(lines) or "(no results)"))

    raw = wrap_untrusted("\n\n".join(blocks))

    llm = get_llm(temperature=0.1)
    notes = text_of(llm.invoke([
        SystemMessage(content=system_prompt(
            "Research analyst: write concise notes answering each question using ONLY "
            "the untrusted source block. Keep each source URL next to the facts it "
            "supports. Do not invent facts.")),
        HumanMessage(content=raw),
    ]))
    return {"research_notes": notes, "guard_flags": sorted(set(flags))}
>>>>>>> 4b00f85 (Second Commit)
