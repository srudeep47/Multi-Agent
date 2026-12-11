<<<<<<< HEAD
from pydantic import BaseModel, Field
from llm import get_llm
import settings
from langsmith import traceable
=======
from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, Field

from guardrails import system_prompt
from llm import get_llm
import settings

>>>>>>> 4b00f85 (Second Commit)

class Plan(BaseModel):
    sub_questions: list[str] = Field(
        description="Focused research questions that together cover the topic"
    )


def planner_agent(state: dict) -> dict:
    llm = get_llm(temperature=0.2).with_structured_output(Plan)
<<<<<<< HEAD
    plan = llm.invoke(
        f"Break this topic into exactly {settings.MAX_SUBQUESTIONS} focused, "
        f"web-searchable research questions.\n\nTopic: {state['topic']}"
    )
    return {
        "sub_questions": plan.sub_questions[: settings.MAX_SUBQUESTIONS],
        "revision_count": 0,
    }
=======
    plan = llm.invoke([
        SystemMessage(content=system_prompt(
            "Planner: split a research topic into web-searchable questions.")),
        HumanMessage(content=(
            f"Break this topic into exactly {settings.MAX_SUBQUESTIONS} focused questions.\n\n"
            f"<topic>{state['topic']}</topic>")),
    ])
    questions = [q.strip()[:200] for q in plan.sub_questions if q.strip()]
    return {"sub_questions": questions[: settings.MAX_SUBQUESTIONS], "revision_count": 0}
>>>>>>> 4b00f85 (Second Commit)
