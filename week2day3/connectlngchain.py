import os

# Turn LangSmith tracking ON
os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_API_KEY"] = "LANGSMITH_API_KEY"   # <-- paste your key
os.environ["LANGSMITH_PROJECT"] = "tracingVectorsearch"         # runs are grouped under this name
os.environ["OPENAI_API_KEY"] = "OPENAI_API_KEY" # <-- paste your key

print("LangSmith is connected!")
