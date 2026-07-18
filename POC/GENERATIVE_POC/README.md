# Generative POC — LLM vs SLM, Judged Pairwise

Demonstrates the classic **LLM-as-a-judge** pattern from
`DOCS/llm-slm-as-judge.md` (Section 6.1 architecture): two models each
generate an answer to the same prompt, and a third model judges which
answer is better.

## What it does, step by step

1. **`prompts.py`** holds a fixed list of 6 varied test prompts (factual,
   math/reasoning, coding, creative, summarization, instruction-following).
   This is the fixed eval set — same prompts every run, so results are
   comparable.

2. **`models.py`** builds two LangChain chat clients:
   - `get_groq_llm()` → Groq-hosted `openai/gpt-oss-120b` (the **LLM**
     contender, and also the judge — see step 4).
   - `get_ollama_slm()` → local `qwen3:0.6b` via Ollama (the **SLM**
     contender).

3. **`generate.py` → `generate_responses(prompt, logger)`** sends the same
   prompt to both clients and returns `{"groq": ..., "ollama": ...}`. Every
   prompt and every raw response is logged as it happens.

4. **`judge.py` → `judge_pair(prompt, response_groq, response_ollama,
   logger)`** is the judge step:
   - Builds a Pydantic schema `JudgeVerdict` (`winner`, `score_a`,
     `score_b`, `reasoning`) and calls
     `get_groq_llm().with_structured_output(JudgeVerdict)` — this forces
     the judge LLM to return a parsed, typed object instead of free text.
   - **Randomizes which response is labeled "A" vs "B"** on every call
     (`random.random() < 0.5`) before sending them to the judge. This
     guards against *position bias* (judges tending to favor whichever
     answer appears first) — see `DOCS/llm-slm-as-judge.md` Section 8.
   - Maps the judge's "A"/"B" verdict back to `"groq"`/`"ollama"` so the
     result is unambiguous regardless of how the order was shuffled.

5. **`main.py`** is the entrypoint that ties it together:
   - Loads `POC/.env` for `GROQ_API_KEY`, `GROQ_MODEL`, `OLLAMA_MODEL`.
   - Sets up a logger that writes to **both** the console and
     `POC/logs/run_<UTC timestamp>.log` (UTF-8 file handler, so the full
     unicode judge reasoning is preserved even if the terminal can't
     render it).
   - Loops over all 6 prompts: generate → judge → tally the winner
     (`groq` / `ollama` / `tie`).
   - Writes everything (every prompt, both raw responses, and the full
     verdict) to `POC/results.json`, plus a final win/loss/tie tally.

## Good practices used here (and why)

- **Position-bias mitigation** — `judge.py` randomizes the A/B order per
  question before showing the two answers to the judge, then maps the
  verdict back to the real source. Without this, judges systematically
  favor whichever answer is shown first/second. See `judge.py:judge_pair`.
- **Structured output instead of free text** — the judge is called via
  `.with_structured_output(JudgeVerdict)` (a Pydantic model), so the result
  is always a validated, typed object (`winner`, `score_a`, `score_b`,
  `reasoning`) rather than text you'd have to parse and hope is
  well-formed. See `judge.py`.
- **Judge temperature = 0** — `judge_pair` calls `get_groq_llm(temperature=0.0)`
  so the judge is as deterministic/consistent as possible across runs,
  while the *generating* models keep a higher temperature (`0.3` default)
  for natural variation. See `judge.py` vs `models.py`.
- **Forced justification, not just a score** — the schema requires
  `reasoning` on every verdict, so every winner/score is auditable, not a
  black-box number.
- **Fixed, reusable eval set** — `prompts.py` is a static list covering
  distinct task types (factual, math, coding, creative, summarization,
  instruction-following), so runs are comparable over time instead of
  judging on ad-hoc questions each run.
- **Fail fast on missing config** — `main.py` checks `GROQ_API_KEY`,
  `GROQ_MODEL`, `OLLAMA_MODEL` are all set *before* making any model calls,
  and exits with a clear error instead of failing halfway through a run.
- **Full audit trail, not just a final score** — every prompt, both raw
  responses, the shuffled A/B order, and the judge's full reasoning are
  logged to `POC/logs/run_<timestamp>.log` *and* written to
  `POC/results.json`, so any verdict can be independently checked after
  the fact without re-running anything.
- **UTF-8-safe logging** — the console log handler is explicitly wrapped
  with UTF-8 encoding (`open(sys.stdout.fileno(), encoding="utf-8", ...)`),
  because Windows terminals often default to `cp1252`, which crashes on
  the unicode characters (smart quotes, non-breaking hyphens, etc.) models
  routinely produce. See `main.py:setup_logger`.
- **No hardcoded model identity leakage in the judge prompt** — the judge
  is told "Response A" / "Response B", never "Groq's answer" / "Ollama's
  answer" — this avoids the judge being biased by which *vendor* produced
  an answer rather than judging the answer on its merits.

## Run it

```bash
POC/.venv/Scripts/python GENERATIVE_POC/main.py
```

(Run from the `POC/` directory, or adjust the path — `main.py` resolves
`POC/.env`, `POC/logs/`, and `POC/results.json` relative to its own file
location, so it works either way.)

Requires:
- `GROQ_API_KEY` set in `POC/.env`.
- Ollama running locally with the model in `OLLAMA_MODEL` (`.env`) pulled,
  e.g. `ollama pull qwen3:0.6b`.

## How to verify it actually worked

- Read `POC/logs/run_<timestamp>.log` — it contains every prompt, both raw
  model responses, the exact A/B order sent to the judge, and the judge's
  full reasoning for every verdict, in order.
- Read `POC/results.json` — structured version of the same data plus the
  final tally, e.g. `{"groq": 5, "ollama": 0, "tie": 1}`.
- Nothing here is mocked: both `generate_responses` and `judge_pair` make
  real API/local calls each run, so a non-empty log + populated
  `results.json` is direct evidence the pipeline ran end-to-end.
