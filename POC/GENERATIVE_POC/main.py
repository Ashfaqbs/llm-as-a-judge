"""LLM-as-judge POC entrypoint.

Runs each prompt through:
  1. Groq LLM (openai/gpt-oss-120b)   -- contender A
  2. Ollama SLM (qwen3:0.6b)          -- contender B
Then judges the pair with the Groq LLM as an impartial judge,
logs every step, and writes a verifiable results.json.
"""

import json
import logging
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

CODE_DIR = Path(__file__).resolve().parent
POC_DIR = CODE_DIR.parent
sys.path.insert(0, str(CODE_DIR))

load_dotenv(POC_DIR / ".env")

from generate import generate_responses  # noqa: E402
from judge import judge_pair  # noqa: E402
from prompts import EVAL_PROMPTS  # noqa: E402


def setup_logger() -> logging.Logger:
    logs_dir = POC_DIR / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    log_path = logs_dir / f"run_{timestamp}.log"

    logger = logging.getLogger("llm_judge_poc")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    stream_handler = logging.StreamHandler(
        open(sys.stdout.fileno(), mode="w", encoding="utf-8", buffering=1, closefd=False)
    )
    fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    file_handler.setFormatter(fmt)
    stream_handler.setFormatter(fmt)
    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)

    logger.info("Log file: %s", log_path)
    return logger


def main() -> None:
    logger = setup_logger()

    required_env = ["GROQ_API_KEY", "GROQ_MODEL", "OLLAMA_MODEL"]
    missing = [k for k in required_env if not os.environ.get(k)]
    if missing:
        logger.error("Missing required env vars: %s", missing)
        sys.exit(1)

    results = []
    tally = {"groq": 0, "ollama": 0, "tie": 0}

    for item in EVAL_PROMPTS:
        logger.info("=" * 80)
        logger.info("PROMPT [%s] (%s): %s", item["id"], item["category"], item["prompt"])

        responses = generate_responses(item["prompt"], logger)
        verdict = judge_pair(item["prompt"], responses["groq"], responses["ollama"], logger)

        tally[verdict["winner_source"]] += 1

        results.append(
            {
                "id": item["id"],
                "category": item["category"],
                "prompt": item["prompt"],
                "responses": responses,
                "verdict": verdict,
            }
        )

        logger.info(
            "RESULT [%s]: winner=%s (A=%s B=%s) score_groq=%s score_ollama=%s",
            item["id"],
            verdict["winner_source"],
            verdict["a_source"],
            verdict["b_source"],
            verdict["score_a"] if verdict["a_source"] == "groq" else verdict["score_b"],
            verdict["score_a"] if verdict["a_source"] == "ollama" else verdict["score_b"],
        )

    summary = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "groq_model": os.environ["GROQ_MODEL"],
        "ollama_model": os.environ["OLLAMA_MODEL"],
        "tally": tally,
        "results": results,
    }

    results_path = POC_DIR / "results.json"
    results_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    logger.info("=" * 80)
    logger.info("FINAL TALLY: %s", tally)
    logger.info("Results written to: %s", results_path)


if __name__ == "__main__":
    main()
