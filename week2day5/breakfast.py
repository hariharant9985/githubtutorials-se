import os
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
load_dotenv(override=True)

llm = ChatOpenAI(model="gpt-4o-m" \
"ini",temperature=0.2,max_tokens=200)
llm.stream(print)
prompt = (
    "Give me exactly 5 healthy breakfast ideas. "
    "Format: numbered list (1. through 5.), one line each, no preamble, no closing text."
)

for chunk in llm.stream(prompt):
    print(chunk.content, end="", flush=True)
print()