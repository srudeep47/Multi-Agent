<<<<<<< HEAD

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
=======
import hmac
import logging
import threading
import time
import uuid
from collections import defaultdict, deque
from datetime import date
from pathlib import Path
import json
import queue
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import settings  # keep before graph import: loads env for LangSmith
from graph import build_graph
from guardrails import (
    AI_DISCLAIMER, GuardrailViolation, audit, topic_fingerprint, validate_topic,
)

log = logging.getLogger("research.app")

# API docs/schema disabled: nothing to expose to anonymous visitors
app = FastAPI(title="Multi-Agent Research", docs_url=None, redoc_url=None, openapi_url=None)
>>>>>>> 4b00f85 (Second Commit)
graph = build_graph()

_run_lock = threading.Lock()

<<<<<<< HEAD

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

=======
if not settings.APP_ACCESS_KEY:
    log.warning("APP_ACCESS_KEY is not set: the API is open to anyone who can reach it")

# ---- abuse controls ---------------------------------------------------------
_hits: dict[str, deque] = defaultdict(deque)
_daily = {"date": None, "count": 0}


def _rate_limit(ip: str):
    now = time.monotonic()
    q = _hits[ip]
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= settings.MAX_REQUESTS_PER_MINUTE_PER_IP:
        audit("rate_limited", ip_hash=topic_fingerprint(ip))
        raise HTTPException(status_code=429, detail="Too many requests. Slow down.")
    q.append(now)


def _daily_cap_ok() -> bool:
    today = date.today()
    if _daily["date"] != today:
        _daily["date"], _daily["count"] = today, 0
    if _daily["count"] >= settings.MAX_RUNS_PER_DAY:
        return False
    _daily["count"] += 1
    return True


class ResearchRequest(BaseModel):
    topic: str = Field(min_length=3, max_length=settings.MAX_TOPIC_CHARS * 2)


def _check_key(key: str):
    expected = settings.APP_ACCESS_KEY
    if expected and not hmac.compare_digest(key.encode(), expected.encode()):
        audit("auth_failed")
        raise HTTPException(status_code=401, detail="Invalid access key")


@app.middleware("http")
async def security_headers(request: Request, call_next):
    resp = await call_next(request)
    resp.headers["Content-Security-Policy"] = (
        "default-src 'self'; script-src 'self' 'unsafe-inline'; "
        "style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
        "frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Referrer-Policy"] = "no-referrer"
    if request.url.path.startswith("/api/"):
        resp.headers["Cache-Control"] = "no-store"
    return resp


@app.post("/api/research")
async def research(req: ResearchRequest, request: Request,
                   x_access_key: str = Header(default="")):
    _check_key(x_access_key)
    _rate_limit(request.client.host if request.client else "unknown")
    run_id = uuid.uuid4()

    # Guardrail: validate and sanitise input before it reaches any model
    try:
        topic, in_flags = validate_topic(req.topic)
    except GuardrailViolation as e:
        audit("input_blocked", run_id=str(run_id), reason=e.code,
              topic_hash=topic_fingerprint(req.topic), topic_len=len(req.topic))
        log.warning("run=%s blocked reason=%s", run_id, e.code)
        raise HTTPException(status_code=400, detail=e.message)

    if not _run_lock.acquire(blocking=False):
        raise HTTPException(status_code=429, detail="Busy with another request. Try again in a minute.")
    try:
        if not _daily_cap_ok():
            audit("daily_cap_reached", run_id=str(run_id))
            raise HTTPException(status_code=429, detail="Daily usage limit reached. Try again tomorrow.")
        log.info("run=%s started topic=%r flags=%s", run_id, topic, in_flags)
        result = await run_in_threadpool(
            graph.invoke,
            {"topic": topic, "guard_flags": in_flags},
            {
                "run_id": run_id,
                "run_name": "research-pipeline",
                "tags": ["multi-agent", "gemini-free", "web"],
                "metadata": {"model": settings.MODEL_NAME, "source": "web",
                             "topic_hash": topic_fingerprint(topic)},
            },
        )
    except HTTPException:
        raise
    except Exception as e:
        audit("run_failed", run_id=str(run_id), error_type=type(e).__name__)
        log.exception("run=%s failed", run_id)
        raise HTTPException(status_code=502, detail="Pipeline failed (possibly Gemini rate limit). Try again shortly.")
    finally:
        _run_lock.release()

    flags = result.get("guard_flags", [])
    review = result.get("review_required", True)
    audit("run_completed", run_id=str(run_id), topic_hash=topic_fingerprint(topic),
          revisions=result.get("revision_count", 0), review_required=review, flags=flags)
    log.info("run=%s finished revisions=%s review_required=%s",
             run_id, result.get("revision_count", 0), review)

    pdf = result.get("pdf_path")
>>>>>>> 4b00f85 (Second Commit)
    return {
        "report": result["draft"],
        "revisions": result.get("revision_count", 0),
        "pdf": Path(pdf).name if pdf else None,
<<<<<<< HEAD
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
=======
        "trace_id": str(run_id),
        "review_required": review,
        "guard_flags": flags,
        "disclaimer": AI_DISCLAIMER,
    }

# ---- streaming endpoint (live progress for the web page) --------------------
_STAGES = ["planner", "researcher", "writer", "critic", "publisher"]
_STAGE_MESSAGES = {
    "planner": "Planning research questions...",
    "researcher": "Searching the web and taking notes...",
    "writer": "Writing the report...",
    "critic": "Reviewing the draft...",
    "publisher": "Saving the report...",
}


def _sse(payload: dict) -> str:
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"


def _next_stage(node: str, state: dict):
    if node == "critic":
        done = state.get("approved") or state.get("revision_count", 0) >= settings.MAX_REVISIONS
        return "publisher" if done else "writer"
    return {"planner": "researcher", "researcher": "writer", "writer": "critic"}.get(node)


@app.post("/api/research/stream")
async def research_stream(req: ResearchRequest, request: Request,
                          x_access_key: str = Header(default="")):
    _check_key(x_access_key)
    _rate_limit(request.client.host if request.client else "unknown")
    run_id = uuid.uuid4()

    try:
        topic, in_flags = validate_topic(req.topic)
    except GuardrailViolation as e:
        audit("input_blocked", run_id=str(run_id), reason=e.code,
              topic_hash=topic_fingerprint(req.topic), topic_len=len(req.topic))
        log.warning("run=%s blocked reason=%s", run_id, e.code)
        raise HTTPException(status_code=400, detail=e.message)

    config = {
        "run_id": run_id,
        "run_name": "research-pipeline",
        "tags": ["multi-agent", "gemini-free", "web", "stream"],
        "metadata": {"model": settings.MODEL_NAME, "source": "web",
                     "topic_hash": topic_fingerprint(topic)},
    }

    def generate():
        if not _run_lock.acquire(blocking=False):
            yield _sse({"type": "error", "message": "Busy with another request. Try again in a minute."})
            return

        q: queue.Queue = queue.Queue()

        def worker():
            # Runs the whole pipeline in ONE thread so LangSmith tracing stays intact.
            # The lock is released here, so a client that disconnects mid-run
            # cannot start a second run on top of the first.
            final = {"topic": topic, "guard_flags": in_flags}
            try:
                if not _daily_cap_ok():
                    audit("daily_cap_reached", run_id=str(run_id))
                    q.put(("error", "Daily usage limit reached. Try again tomorrow."))
                    return
                log.info("run=%s started (stream) topic=%r flags=%s", run_id, topic, in_flags)
                for update in graph.stream({"topic": topic, "guard_flags": in_flags},
                                           config, stream_mode="updates"):
                    for node, out in update.items():
                        out = out or {}
                        final.update(out)
                        q.put(("update", (node, out, dict(final))))
                audit("run_completed", run_id=str(run_id), topic_hash=topic_fingerprint(topic),
                      revisions=final.get("revision_count", 0),
                      review_required=final.get("review_required", True),
                      flags=final.get("guard_flags", []))
                q.put(("done", final))
            except Exception as e:
                audit("run_failed", run_id=str(run_id), error_type=type(e).__name__)
                log.exception("run=%s failed", run_id)
                q.put(("error", "Pipeline failed (possibly Gemini rate limit). Try again shortly."))
            finally:
                _run_lock.release()

        try:
            threading.Thread(target=worker, daemon=True).start()
        except Exception:
            _run_lock.release()
            yield _sse({"type": "error", "message": "Could not start the run."})
            return

        yield _sse({"type": "stage", "node": "planner", "status": "running",
                    "message": _STAGE_MESSAGES["planner"]})

        while True:
            kind, payload = q.get()
            if kind == "update":
                node, out, state = payload
                if node not in _STAGES:
                    continue  # e.g. the guard node
                event = {"type": "stage", "node": node, "status": "completed"}
                if node == "planner":
                    event["sub_questions"] = out.get("sub_questions", [])
                if node == "writer":
                    event["revision_count"] = out.get("revision_count", 0)
                if node == "critic":
                    event["approved"] = bool(out.get("approved"))
                    event["feedback"] = out.get("feedback", "")
                yield _sse(event)
                nxt = _next_stage(node, state)
                if nxt:
                    yield _sse({"type": "stage", "node": nxt, "status": "running",
                                "message": _STAGE_MESSAGES[nxt]})
            elif kind == "done":
                final = payload
                pdf = final.get("pdf_path")
                yield _sse({
                    "type": "complete",
                    "report": final.get("draft", ""),
                    "revisions": final.get("revision_count", 0),
                    "pdf": Path(pdf).name if pdf else None,
                    "trace_id": str(run_id),
                    "review_required": final.get("review_required", True),
                    "guard_flags": final.get("guard_flags", []),
                    "disclaimer": AI_DISCLAIMER,
                })
                return
            else:  # error
                yield _sse({"type": "error", "message": payload})
                return

    return StreamingResponse(
        generate(), media_type="text/event-stream",
        headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"})
@app.get("/api/download/{name}")
def download(name: str, x_access_key: str = Header(default="")):
    _check_key(x_access_key)
    path = Path("outputs") / Path(name).name
    if path.suffix.lower() != ".pdf" or not path.is_file():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(path, media_type="application/pdf", filename=path.name)


Path("static").mkdir(exist_ok=True)
app.mount("/", StaticFiles(directory="static", html=True), name="static")   
>>>>>>> 4b00f85 (Second Commit)
