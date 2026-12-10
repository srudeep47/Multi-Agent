import os
from dotenv import load_dotenv

# Must run before LangChain/LangSmith are imported so tracing env vars are picked up
load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
REQUESTS_PER_MINUTE = int(os.getenv("GEMINI_RPM", "5"))
MAX_REVISIONS = int(os.getenv("MAX_REVISIONS", "1"))

MAX_SUBQUESTIONS = 3
SEARCH_RESULTS_PER_QUESTION = 3