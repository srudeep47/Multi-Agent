import re
from pathlib import Path
from markdown_pdf import MarkdownPdf, Section

@traceable(name="publisher_agent", run_type="chain", tags=["agent", "publisher"])
def publisher_agent(state: dict) -> dict:
    slug = re.sub(r"[^a-z0-9]+", "-", state["topic"].lower()).strip("-")[:50]
    out = Path("outputs")
    out.mkdir(exist_ok=True)

    md_path = out / f"{slug}.md"
    md_path.write_text(state["draft"], encoding="utf-8")

    pdf_path = out / f"{slug}.pdf"
    try:
        pdf = MarkdownPdf(toc_level=2)
        pdf.meta["title"] = state["topic"]
        pdf.add_section(Section(state["draft"], toc=False))
        pdf.save(str(pdf_path))
    except Exception as e:
        # A PDF failure should not lose the report; the .md is already saved
        print(f"PDF export failed: {e}")
        pdf_path = None

    return {"output_path": str(md_path), "pdf_path": str(pdf_path) if pdf_path else ""}