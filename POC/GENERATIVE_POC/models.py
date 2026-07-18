"""Model client factories for the LLM-as-judge POC."""

import os

from langchain_groq import ChatGroq
from langchain_ollama import ChatOllama


def get_groq_llm(temperature: float = 0.3) -> ChatGroq:
    """Groq-hosted LLM contender / judge."""
    return ChatGroq(
        model=os.environ["GROQ_MODEL"],
        api_key=os.environ["GROQ_API_KEY"],
        temperature=temperature,
    )


def get_ollama_slm(temperature: float = 0.3) -> ChatOllama:
    """Locally-hosted SLM contender via Ollama."""
    return ChatOllama(
        model=os.environ["OLLAMA_MODEL"],
        base_url=os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434"),
        temperature=temperature,
    )
