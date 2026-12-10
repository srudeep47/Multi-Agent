from pydantic import BaseModel, Field
from llm import get_llm
import settings
from langsmith import traceable

class Plan(BaseModel):
    sub_questions: list[str] = Field(
        description="Focused research questions that together cover the topic"
    )


def planner_agent(state: dict) -> dict:
    llm = get_llm(temperature=0.2).with_structured_output(Plan)
    plan = llm.invoke(
        f"Break this topic into exactly {settings.MAX_SUBQUESTIONS} focused, "
        f"web-searchable research questions.\n\nTopic: {state['topic']}"
    )
    return {
        "sub_questions": plan.sub_questions[: settings.MAX_SUBQUESTIONS],
        "revision_count": 0,
    }