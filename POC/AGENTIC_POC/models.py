"""Model client factory for the agentic judge POC (judge side runs on Groq)."""

import os

from langchain_groq import ChatGroq


def get_groq_llm(temperature: float = 0.3) -> ChatGroq:
    return ChatGroq(
        model=os.environ["GROQ_MODEL"],
        api_key=os.environ["GROQ_API_KEY"],
        temperature=temperature,
    )
