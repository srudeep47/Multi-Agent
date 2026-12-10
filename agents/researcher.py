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