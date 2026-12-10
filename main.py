import sys
import settings  # keep first: loads .env before LangChain/LangSmith import
from graph import build_graph


def main():
    topic = " ".join(sys.argv[1:]) or input("Research topic: ")
    app = build_graph()

    result = app.invoke(
        {"topic": topic},
        config={
            "run_name": "research-pipeline",
            "tags": ["multi-agent", "gemini-free"],
            "metadata": {"topic": topic, "model": settings.MODEL_NAME},
        },
    )
    print(f"\nDone. Report saved to: {result['output_path']}")
    print(f"PDF: {result.get('pdf_path') or 'not created'}")
    print(f"Revisions used: {result.get('revision_count', 0)}")


if __name__ == "__main__":
    main()