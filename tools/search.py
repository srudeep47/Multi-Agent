from ddgs import DDGS
from langsmith import traceable


@traceable(run_type="tool", name="web_search")
def web_search(query: str, max_results: int = 3) -> list[dict]:
    """Free web search. Costs no Gemini quota."""
    try:
        results = DDGS().text(query, max_results=max_results)
    except Exception as e:
        return [{"title": "search failed", "href": "", "body": str(e)}]
    return [
        {"title": r.get("title", ""), "href": r.get("href", ""), "body": r.get("body", "")}
        for r in results
    ]