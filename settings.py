import os
from dotenv import load_dotenv

# Must run before LangChain/LangSmith are imported so tracing env vars are picked up
load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
REQUESTS_PER_MINUTE = int(os.getenv("GEMINI_RPM", "5"))
MAX_REVISIONS = int(os.getenv("MAX_REVISIONS", "1"))

MAX_SUBQUESTIONS = 3
<<<<<<< HEAD
SEARCH_RESULTS_PER_QUESTION = 3
=======
SEARCH_RESULTS_PER_QUESTION = 3

# --- Security / guardrails ---
MAX_TOPIC_CHARS = int(os.getenv("MAX_TOPIC_CHARS", "200"))
BLOCK_ON_INJECTION = os.getenv("BLOCK_ON_INJECTION", "true").lower() == "true"
MAX_RUNS_PER_DAY = int(os.getenv("MAX_RUNS_PER_DAY", "40"))
MAX_REQUESTS_PER_MINUTE_PER_IP = int(os.getenv("MAX_REQUESTS_PER_MINUTE_PER_IP", "6"))
AUDIT_LOG_PATH = os.getenv("AUDIT_LOG_PATH", "audit.jsonl")
CANARY_TOKEN = os.getenv("CANARY_TOKEN", "CANARY-7f3a9c1e")
APP_ACCESS_KEY = os.getenv("APP_ACCESS_KEY", "")
>>>>>>> 4b00f85 (Second Commit)
