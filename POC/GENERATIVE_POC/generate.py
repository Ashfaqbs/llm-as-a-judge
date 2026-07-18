"""Generate responses from the Groq LLM contender and the Ollama SLM contender."""

from models import get_groq_llm, get_ollama_slm


def generate_responses(prompt: str, logger) -> dict:
    groq_llm = get_groq_llm()
    ollama_slm = get_ollama_slm()

    logger.info("GENERATE | Groq prompt: %s", prompt)
    groq_response = groq_llm.invoke(prompt).content
    logger.info("GENERATE | Groq response: %s", groq_response)

    logger.info("GENERATE | Ollama prompt: %s", prompt)
    ollama_response = ollama_slm.invoke(prompt).content
    logger.info("GENERATE | Ollama response: %s", ollama_response)

    return {"groq": groq_response, "ollama": ollama_response}
