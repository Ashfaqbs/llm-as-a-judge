"""Fixed set of varied evaluation prompts for the POC."""

EVAL_PROMPTS = [
    {
        "id": "factual-1",
        "category": "factual",
        "prompt": "What is the capital of Australia, and why is it not Sydney or Melbourne?",
    },
    {
        "id": "math-1",
        "category": "reasoning/math",
        "prompt": "A train travels 60 km in 45 minutes. What is its average speed in km/h? Show your work.",
    },
    {
        "id": "coding-1",
        "category": "coding",
        "prompt": "Write a Python function `is_palindrome(s: str) -> bool` that ignores spaces and capitalization.",
    },
    {
        "id": "creative-1",
        "category": "creative",
        "prompt": "Write a two-sentence horror story about a smart home device.",
    },
    {
        "id": "summarization-1",
        "category": "summarization",
        "prompt": (
            "Summarize in one sentence: Photosynthesis is the process by which green plants, "
            "algae, and some bacteria convert light energy, usually from the sun, into chemical "
            "energy stored in glucose. This process uses carbon dioxide and water, and releases "
            "oxygen as a byproduct. It occurs primarily in the chloroplasts of plant cells, where "
            "chlorophyll absorbs light energy."
        ),
    },
    {
        "id": "instruction-1",
        "category": "instruction-following",
        "prompt": (
            "List exactly 3 benefits of unit testing. Respond only with a numbered list, "
            "no introduction or conclusion."
        ),
    },
]
