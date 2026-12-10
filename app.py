
import threading
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import json
from fastapi.responses import StreamingResponse
import settings
from graph import build_graph

app = FastAPI(title="Multi-Agent Research")
graph = build_graph()

_run_lock = threading.Lock()


class ResearchRequest(BaseModel):
    topic: str = Field(min_length=3, max_length=200)


@app.post("/api/research")
async def research(req: ResearchRequest):
    topic = req.topic.strip()

    if not _run_lock.acquire(blocking=False):
        raise HTTPException(
            status_code=429,
            detail="Busy with another request. Try again in a minute."
        )

    try:
        result = await run_in_threadpool(
            graph.invoke,
            {"topic": topic},
            {
                "run_name": "research-pipeline",
                "tags": ["multi-agent", "gemini-free", "web"],
                "metadata": {
                    "topic": topic,
                    "model": settings.MODEL_NAME,
                    "source": "web"
                },
            },
        )

    except Exception as e:
        print(f"Pipeline failed: {e}")
        raise HTTPException(
            status_code=502,
            detail="Pipeline failed (possibly Gemini rate limit). Try again shortly."
        )

    finally:
        _run_lock.release()

    pdf = result.get("pdf_path")

    return {
        "report": result["draft"],
        "revisions": result.get("revision_count", 0),
        "pdf": Path(pdf).name if pdf else None,
    }


@app.get("/api/download/{name}")
def download(name: str):
    path = Path("outputs") / Path(name).name

    if not path.is_file():
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(
        path,
        media_type="application/pdf",
        filename=path.name
    )

def make_event(data: dict):
    return f"data: {json.dumps(data)}\n\n"


@app.post("/api/research/stream")
async def research_stream(req: ResearchRequest):
    topic = req.topic.strip()

    if not _run_lock.acquire(blocking=False):
        raise HTTPException(
            status_code=429,
            detail="Another research task is running."
        )

    def generate():
        revision_count = 0
        draft = ""
        output_path = None
        pdf_path = None
        approved = False

        messages = {
            "planner": "Breaking the topic into focused research questions...",
            "researcher": "Searching the web and analyzing research findings...",
            "writer": "Preparing the research report...",
            "critic": "Reviewing factual accuracy, clarity and sources...",
            "publisher": "Saving the final research report..."
        }

        try:
            yield make_event({
                "type": "stage",
                "node": "planner",
                "status": "running",
                "message": messages["planner"]
            })

            config = {
                "run_name": "research-pipeline",
                "tags": ["multi-agent", "gemini-free", "web"],
                "metadata": {
                    "topic": topic,
                    "model": settings.MODEL_NAME,
                    "source": "web"
                }
            }

            for update in graph.stream(
                {"topic": topic},
                config=config,
                stream_mode="updates"
            ):
                for node, output in update.items():

                    if node == "planner":
                        yield make_event({
                            "type": "stage",
                            "node": node,
                            "status": "completed",
                            "sub_questions": output.get("sub_questions", [])
                        })

                        next_node = "researcher"

                    elif node == "researcher":
                        yield make_event({
                            "type": "stage",
                            "node": node,
                            "status": "completed",
                            "message": "Research findings collected."
                        })

                        next_node = "writer"

                    elif node == "writer":
                        draft = output.get("draft", draft)
                        revision_count = output.get(
                            "revision_count", revision_count
                        )

                        yield make_event({
                            "type": "stage",
                            "node": node,
                            "status": "completed",
                            "revision_count": revision_count
                        })

                        next_node = "critic"

                    elif node == "critic":
                        approved = output.get("approved", False)

                        yield make_event({
                            "type": "stage",
                            "node": node,
                            "status": "completed",
                            "approved": approved,
                            "feedback": output.get("feedback", "")
                        })

                        if approved or revision_count >= settings.MAX_REVISIONS:
                            next_node = "publisher"
                        else:
                            next_node = "writer"

                    elif node == "publisher":
                        output_path = output.get("output_path")
                        pdf_path = output.get("pdf_path")

                        yield make_event({
                            "type": "stage",
                            "node": node,
                            "status": "completed"
                        })

                        yield make_event({
                            "type": "complete",
                            "report": draft,
                            "revisions": revision_count,
                            "output_path": output_path,
                            "pdf": Path(pdf_path).name if pdf_path else None
                        })

                        continue

                    if node != "publisher":
                        message = messages[next_node]

                        if next_node == "writer" and node == "critic":
                            message = (
                                f"Applying reviewer feedback. "
                                f"Revision {revision_count + 1}..."
                            )

                        yield make_event({
                            "type": "stage",
                            "node": next_node,
                            "status": "running",
                            "message": message
                        })

        except Exception as e:
            print(f"Pipeline failed: {e}")

            yield make_event({
                "type": "error",
                "message": "Research failed. Check server logs."
            })

        finally:
            _run_lock.release()

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )


app.mount("/", StaticFiles(directory="static", html=True), name="static")
