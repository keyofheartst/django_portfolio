# ai_core/guardrails.py

from ai_core.config import OUT_OF_SCOPE_MESSAGE

IN_SCOPE_KEYWORDS = [
    "project", "experience", "data", "architecture",
    "etl", "warehouse", "airflow", "performance",
    "design", "decision", "leadership"
]

def is_in_scope(question: str) -> bool:
    q = question.lower()
    return any(keyword in q for keyword in IN_SCOPE_KEYWORDS)

def out_of_scope_response() -> str:
    return OUT_OF_SCOPE_MESSAGE
