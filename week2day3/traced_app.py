"""
Week 2 Day 3: a small LangChain app, traced by LangSmith with env vars only.

Nothing here imports or calls LangSmith. Tracing is switched on by:

os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_API_KEY"] = "LANGSMITH_API_KEY"   # <-- paste your key
os.environ["LANGSMITH_PROJECT"] = "my-first-app"          # runs are grouped under this name
os.environ["OPENAI_API_KEY"] = "OPENAI_API_KEY"  

"""

import os
import sys

from dotenv import load_dotenv
load_dotenv()

from langchain_openai import ChatOpenAI

def preflight() -> None:
    """Tracing is silent when off, so check the environment before running.

    This only reads environment variables. It does not touch LangSmith.
    """
    problems = []

    if not os.environ.get("OPENAI_API_KEY"):
        problems.append("OPENAI_API_KEY is not set")

    if os.environ.get("LANGSMITH_TRACING", "").lower() != "true":
        problems.append(
            'LANGSMITH_TRACING is not "true" (older tutorials use '
            "LANGCHAIN_TRACING_V2, which is the previous naming)"
        )

    if not os.environ.get("LANGSMITH_API_KEY"):
        problems.append("LANGSMITH_API_KEY is not set")

    project = os.environ.get("LANGSMITH_PROJECT")
    if not project:
        problems.append(
            'LANGSMITH_PROJECT is not set, runs would land in "default"'
        )

    if problems:
        print("Pre-flight check failed:")
        for p in problems:
            print(f"  - {p}")
        sys.exit(1)

    print(f"Tracing is ON. Runs will appear in project: {project}\n")


preflight()

llm = ChatOpenAI(model="gpt-4o-mini")

# Three prompts of deliberately different size and shape, so the
# token and latency columns in LangSmith tell you something.
prompts = [
    # 1. Short in, short out
    "In one sentence, what is a vector database ?",
    # 2. Medium: a bit of reasoning, bounded output
    "Give me three pros and three cons of using RAG instead of "
    "fine-tuning, as a short bulleted list.",
    # 3. Long out: asks for a lot of generated text
    "Write a detailed 400-word explanation of how transformer "
    "attention works, aimed at a beginner programmer, with an analogy.",
]

for i, p in enumerate(prompts, start=1):
    print(f"--- run {i} ---")
    print(f"Prompt: {p}\n")
    print(llm.invoke(p).content)
    print()

print("Done. Open smith.langchain.com and look in your project for 3 runs.")