from typing import TypedDict, List


class ResearchState(TypedDict, total=False):
    topic: str
    sub_questions: List[str]
    research_notes: str
    draft: str
    feedback: str
    approved: bool
    revision_count: int
    output_path: str
    pdf_path: str