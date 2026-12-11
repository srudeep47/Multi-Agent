import re
from pathlib import Path
<<<<<<< HEAD
from markdown_pdf import MarkdownPdf, Section

@traceable(name="publisher_agent", run_type="chain", tags=["agent", "publisher"])
def publisher_agent(state: dict) -> dict:
    slug = re.sub(r"[^a-z0-9]+", "-", state["topic"].lower()).strip("-")[:50]
=======

from markdown_pdf import MarkdownPdf, Section

from guardrails import AI_DISCLAIMER, requires_review
from langsmith import traceable

@traceable(name="publisher_agent", run_type="chain", tags=["agent", "publisher"])

def publisher_agent(state: dict) -> dict:
    flags = state.get("guard_flags", [])
    review = requires_review(flags) or not state.get("approved", False)

    banner = f"> **{AI_DISCLAIMER}**\n"
    if review:
        banner += "> **Status: needs human review before use.**\n"
    body = banner + "\n" + state["draft"]

    slug = re.sub(r"[^a-z0-9]+", "-", state["topic"].lower()).strip("-")[:50] or "report"
>>>>>>> 4b00f85 (Second Commit)
    out = Path("outputs")
    out.mkdir(exist_ok=True)

    md_path = out / f"{slug}.md"
<<<<<<< HEAD
    md_path.write_text(state["draft"], encoding="utf-8")
=======
    md_path.write_text(body, encoding="utf-8")
>>>>>>> 4b00f85 (Second Commit)

    pdf_path = out / f"{slug}.pdf"
    try:
        pdf = MarkdownPdf(toc_level=2)
        pdf.meta["title"] = state["topic"]
<<<<<<< HEAD
        pdf.add_section(Section(state["draft"], toc=False))
        pdf.save(str(pdf_path))
    except Exception as e:
        # A PDF failure should not lose the report; the .md is already saved
        print(f"PDF export failed: {e}")
        pdf_path = None

    return {"output_path": str(md_path), "pdf_path": str(pdf_path) if pdf_path else ""}
=======
        pdf.add_section(Section(body, toc=False))
        pdf.save(str(pdf_path))
    except Exception as e:
        print(f"PDF export failed: {e}")
        pdf_path = None

    return {
        "output_path": str(md_path),
        "pdf_path": str(pdf_path) if pdf_path else "",
        "review_required": review,
    }
>>>>>>> 4b00f85 (Second Commit)
