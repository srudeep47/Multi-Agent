from pydantic import BaseModel, Field
from llm import get_llm
from langsmith import traceable

class Review(BaseModel):
    approved: bool = Field(description="True if the report is good enough to publish")
    feedback: str = Field(description="Specific, actionable fixes; empty if approved")


@traceable(name="critic_agent", run_type="chain", tags=["agent", "critic"])
def critic_agent(state: dict) -> dict:
    llm = get_llm(temperature=0.0).with_structured_output(Review)
    review = llm.invoke(
        "Review this report for factual support from the notes, clarity, structure "
        "and missing sources. Approve unless there is a real problem.\n\n"
        f"## Research notes\n{state['research_notes']}\n\n"
        f"## Report\n{state['draft']}"
    )
    return {"approved": review.approved, "feedback": review.feedback}