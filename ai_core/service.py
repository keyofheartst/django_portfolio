# ai_core/service.py

from ai_core.guardrails import is_in_scope, out_of_scope_response
from ai_core.retriever import retrieve_chunks
from ai_core.prompt import build_prompt
from ai_core.config import NOT_ENOUGH_CONTEXT_MESSAGE
from openai import OpenAI
import os
from ai_core.prompt import SYSTEM_PROMPT

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_BASE_URL = os.getenv(
    "OPENROUTER_BASE_URL",
    "https://openrouter.ai/api/v1"
)

client = OpenAI(
    api_key=OPENROUTER_API_KEY,
    base_url=OPENROUTER_BASE_URL,
)

def call_llm(prompt: str) -> str:
    response = client.chat.completions.create(
        model="openai/gpt-4o-mini",  # recommended starter
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
    )

    return response.choices[0].message.content.strip()

def answer(question: str) -> str:
    # 1. Scope guard
    if not is_in_scope(question):
        return out_of_scope_response()

    # 2. Retrieve knowledge
    chunks = retrieve_chunks(question)

    if not chunks:
        return NOT_ENOUGH_CONTEXT_MESSAGE

    # 3. Build prompt
    prompt = build_prompt(question, chunks)

    # 4. Call LLM
    response = call_llm(prompt)

    # 5. Post-processing (simple for now)
    return response.strip()
