from langchain_core.rate_limiters import InMemoryRateLimiter
from langchain_google_genai import ChatGoogleGenerativeAI
import settings

# One limiter shared by ALL agents, because the free quota is per project
_rate_limiter = InMemoryRateLimiter(
    requests_per_second=settings.REQUESTS_PER_MINUTE / 60,
    check_every_n_seconds=0.2,
    max_bucket_size=1,
)


def get_llm(temperature: float = 0.3) -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(
        model=settings.MODEL_NAME,
        google_api_key=settings.GOOGLE_API_KEY,
        temperature=temperature,
        max_retries=4,
        rate_limiter=_rate_limiter,
    )

def text_of(msg) -> str:
    """Return plain text from a model reply, whether content is a str or a list of blocks."""
    content = msg.content
    if isinstance(content, str):
        return content
    parts = []
    for block in content:
        if isinstance(block, str):
            parts.append(block)
        elif isinstance(block, dict) and block.get("type") == "text":
            parts.append(block.get("text", ""))
    return "".join(parts)