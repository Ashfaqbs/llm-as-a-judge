"""Structured pairwise judging using an LLM judge (Groq)."""

import random
from typing import Literal

from pydantic import BaseModel, Field

from models import get_groq_llm

JUDGE_SYSTEM_PROMPT = """You are an impartial evaluation judge for AI model responses.
You will be given a task prompt and two candidate responses, labeled A and B.

Score each response from 1-10 on: correctness, clarity, and completeness.
Do NOT favor a response merely for being longer or more verbose.
Then decide an overall winner: "A", "B", or "tie" if they are equally good.

Be objective and give concrete reasoning that references specifics of each response."""


class JudgeVerdict(BaseModel):
    winner: Literal["A", "B", "tie"] = Field(description="Which response is better overall")
    score_a: int = Field(ge=1, le=10, description="Overall score for response A")
    score_b: int = Field(ge=1, le=10, description="Overall score for response B")
    reasoning: str = Field(description="Concise justification referencing specifics of A and B")


def judge_pair(prompt: str, response_groq: str, response_ollama: str, logger) -> dict:
    """Judge Groq's response vs Ollama's response, randomizing A/B order to avoid position bias."""
    judge_llm = get_groq_llm(temperature=0.0).with_structured_output(JudgeVerdict)

    groq_is_a = random.random() < 0.5
    a_text, b_text = (response_groq, response_ollama) if groq_is_a else (response_ollama, response_groq)
    a_source = "groq" if groq_is_a else "ollama"
    b_source = "ollama" if groq_is_a else "groq"

    user_message = (
        f"TASK PROMPT:\n{prompt}\n\n"
        f"RESPONSE A:\n{a_text}\n\n"
        f"RESPONSE B:\n{b_text}\n\n"
        "Evaluate both responses and return your verdict."
    )

    logger.info("JUDGE CALL | order: A=%s B=%s", a_source, b_source)
    logger.info("JUDGE INPUT:\n%s", user_message)

    verdict: JudgeVerdict = judge_llm.invoke(
        [
            {"role": "system", "content": JUDGE_SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ]
    )

    logger.info("JUDGE VERDICT: %s", verdict.model_dump())

    winner_source = None
    if verdict.winner == "A":
        winner_source = a_source
    elif verdict.winner == "B":
        winner_source = b_source
    else:
        winner_source = "tie"

    return {
        "a_source": a_source,
        "b_source": b_source,
        "winner_label": verdict.winner,
        "winner_source": winner_source,
        "score_a": verdict.score_a,
        "score_b": verdict.score_b,
        "reasoning": verdict.reasoning,
    }
