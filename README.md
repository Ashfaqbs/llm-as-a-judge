# LLM / SLM as a Judge
![alt text](assets/image.png)
This repository is a research writeup plus two working proof-of-concept
implementations of "LLM-as-a-Judge" -- the practice of using a language
model to evaluate, score, gate, or rewrite the output of another model or
system, instead of relying solely on human review or hard-coded metrics.

```text
DOCS/   -- full research document (deep dive, references)
POC/
  GENERATIVE_POC/  -- pairwise A/B judging: two models answer, a third judges
  AGENTIC_POC/     -- insurance agent: guardrail + accuracy judge + retry loop
```

This document is the entry point: what the pattern is, why it exists, where
it shows up in production systems, and how the two POCs in this repository
demonstrate it end to end.

---

## 1. What "LLM-as-a-Judge" means

Traditional automated evaluation of text output relies on either exact
string matching, statistical overlap metrics (BLEU, ROUGE), or human
review. None of these scale well or capture semantic quality:

```text
exact match      ->  brittle, fails on any valid paraphrase
BLEU / ROUGE      ->  measures word overlap, not correctness or helpfulness
human review      ->  accurate but slow, expensive, inconsistent between raters
```

LLM-as-a-Judge replaces or augments this with a model call:

```text
generator model  ->  produces an output
   |
   v
judge model      ->  reads the output (and often the input/context) and
                       returns a structured verdict: a score, a pass/fail,
                       a pairwise winner, or a rewrite
```

The judge can be:

- **LLM-as-judge** -- a large, high-capability model (GPT-4-class,
  Llama-70B+, a large Groq- or cloud-hosted model, Claude). Strong
  reasoning, higher cost and latency per call.
- **SLM-as-judge** -- a small model, roughly under eight billion
  parameters, run locally or at the edge (Phi-3-mini, Llama-3.2-3B,
  Qwen-0.6B). Cheap, fast, weaker reasoning, more prone to inconsistency.

The seminal reference for this pattern is Zheng et al., 2023, "Judging
LLM-as-a-Judge with MT-Bench and Chatbot Arena," which found that a strong
LLM judge agrees with human preference judgments roughly 80-90% of the
time -- close enough to human agreement rates between two different human
raters to be treated as a usable substitute at scale.

---

## 2. Why this pattern exists

| Limitation of the alternative | What an LLM/SLM judge adds |
| --- | --- |
| Human evaluation does not scale | A judge model can score thousands of outputs in minutes with a consistent rubric |
| BLEU/ROUGE/exact-match do not capture meaning, tone, or correctness | A judge model evaluates semantics, not token overlap |
| Comparing two candidate outputs (new prompt vs old, new model vs old) needs a decision procedure | A judge can perform pairwise comparison and produce a reasoned winner |
| Evaluation needs to run continuously, e.g. on every commit or every production request | A judge model can be wired into CI/CD or a live request path |
| Some criteria (helpfulness, tone, groundedness, safety) are not expressible as a formula | A judge is given the criteria in natural language instead of code |

---

## 3. Use cases

1. **Pairwise A/B comparison** -- is a new prompt, model, or fine-tune
   better than the old one. This is what `POC/GENERATIVE_POC` implements.
2. **RAG evaluation / groundedness** -- does a generated answer only
   contain claims supported by the retrieved context, or has it
   hallucinated something. Implemented by `judge_agent_output` in
   `POC/AGENTIC_POC`.
3. **RLAIF (Reinforcement Learning from AI Feedback)** -- using a judge
   model to produce preference labels at scale, in place of or alongside
   human labelers, to train or fine-tune another model.
4. **Automated regression testing for LLM applications** -- running a judge
   over a fixed evaluation set whenever a prompt, model, or pipeline
   changes, to catch quality regressions before release.
5. **Content moderation and safety scoring** -- a judge model flags unsafe,
   toxic, or policy-violating content at scale.
6. **Leaderboards and model arenas** -- ranking many models by running
   judged pairwise battles between them.
7. **Synthetic data filtering** -- scoring generated training examples and
   discarding low-quality ones before they enter a fine-tuning set.
8. **Input guardrails** -- screening a raw request before any downstream
   system acts on it, for prompt injection, jailbreak attempts, or
   out-of-scope requests. Implemented by `judge_user_input` in
   `POC/AGENTIC_POC`.
9. **Tone and diplomacy refinement** -- rewriting a technically correct but
   blunt or harsh draft response before it reaches an end user, without
   altering the underlying facts.

---

## 4. Where this shows up in production, in practice

This is not a purely academic pattern. A non-exhaustive list of how it
appears in real systems and tooling, as of current industry practice:

- **LMSYS Chatbot Arena** uses both human pairwise voting and an automated
  LLM-judge component to rank models against each other.
- **OpenAI Evals** and the **Evals framework ecosystem** provide
  model-graded evaluation as a first-class evaluation type, where a grader
  model scores a candidate completion against a rubric.
- **Anthropic's Constitutional AI / RLAIF work** uses model-generated
  critiques and preference judgments as a training signal, reducing
  reliance on human-labeled preference data.
- **Google's AutoRater / Vertex AI Gen AI Evaluation Service** offers
  built-in, configurable LLM-based evaluators for tasks such as
  groundedness, coherence, and safety, run against a target model's
  output.
- **Amazon Bedrock Model Evaluation** supports "LLM-as-a-judge" evaluation
  jobs, where a designated judge model scores candidate model responses on
  configurable dimensions.
- **Azure AI Content Safety** and **OpenAI's Moderation endpoint** are
  production input/output guardrail services; conceptually the same role
  as `judge_user_input` in this repository's agentic POC, typically backed
  by a purpose-trained classifier rather than a general LLM, but the same
  "judge before it reaches the user or the system" placement in the
  pipeline.
- **RAG evaluation tooling** such as Ragas, DeepEval, and TruLens implement
  groundedness/faithfulness scoring as an LLM-judge call, comparing a
  generated answer against retrieved context -- the same shape as
  `judge_agent_output` in this repository.
- **LLM observability platforms** -- LangSmith, Arize Phoenix, Braintrust,
  Confident AI, and similar tools -- expose "LLM-graded evaluators" as a
  standard feature for scoring production traces after the fact or in a
  CI evaluation run.
- **MLflow's `mlflow.evaluate()`** and **Databricks Mosaic AI Agent
  Evaluation** support model-graded metrics for generative and agentic
  outputs, run as part of a normal ML evaluation workflow.

The common thread across all of these: a judge model call is inserted
either as an offline evaluation step (batch-graded over a dataset, used
for regression testing or leaderboard ranking) or as an inline production
step (a gate or scorer that runs on every real request). Sections 7 and 8
below give the architecture shape for each.

---

## 5. Known pitfalls

A judge model is itself a language model and inherits language-model
failure modes. These are well documented and should be actively guarded
against, not assumed away:

- **Position bias** -- a judge tends to favor whichever candidate is shown
  first (or, depending on the model, second) in a pairwise comparison,
  independent of quality. Mitigation: randomize the presentation order per
  judged item and do not let the judge see which system produced which
  answer.
- **Verbosity bias** -- longer answers are frequently rated as better even
  when they are not more correct. Mitigation: instruct the judge
  explicitly to penalize unnecessary length and reward concision.
- **Self-preference bias** -- a model rates its own outputs, or outputs
  written in a similar style to its own, more favorably. Mitigation: use a
  judge from a different model family than the systems being judged where
  feasible.
- **Confident but wrong** -- a judge can be persuaded by fluent, confident
  phrasing even when the underlying content is factually incorrect,
  especially for math and code. Mitigation: give the judge ground truth or
  test cases to check against wherever available, rather than asking it to
  grade on impression alone.
- **Prompt sensitivity** -- judge output can shift meaningfully based on
  small wording changes to the judge's own instructions. Mitigation: fix
  the rubric, use structured output schemas that force explicit
  justification, and keep the rubric constant across an evaluation run.

---

## 6. LLM judge versus SLM judge

| Aspect | LLM judge (roughly 70B+ parameters) | SLM judge (roughly under 8B parameters) |
| --- | --- | --- |
| Reasoning depth | Handles nuanced, multi-criteria rubrics well | Weaker on subtlety, multi-step reasoning, arithmetic |
| Cost per judgment | Higher -- API cost or larger GPU footprint | Low, often free to run locally |
| Latency | Slower | Fast, especially fully local |
| Agreement with human raters | Higher in published benchmarks | Lower and more variable |
| Data residency | Frequently a hosted API call | Can run fully offline/on-device |
| Best fit | High-stakes evaluation, nuanced rubrics, leaderboards, RLAIF | High-volume cheap pre-filtering, on-device apps, quick smoke checks |

A common production pattern is tiered: a cheap SLM judge does a fast
first-pass filter, and a stronger LLM judge is only invoked for borderline
or sampled cases, controlling cost without giving up coverage.

---

## 7. Reference architecture: generative output judging

Used where a judge reviews a finished output after generation, with no
influence on the generation path itself. This is the shape of
`POC/GENERATIVE_POC`.

```text
                         +-----------------------+
   Prompt   ------------>|   Generator model      |
                         |   (LLM or SLM)         |
                         +-----------+-------------+
                                     | output
                                     v
                         +-----------------------+
                         |   Orchestrator          |
                         +-----------+-------------+
                                     | (prompt, output)
                                     v
                         +-----------------------+
                         |   Judge model            |<--- rubric:
                         |   (accuracy, tone,       |     correctness,
                         |    groundedness, ...)    |     clarity, safety
                         +-----------+-------------+
                                     | verdict: score / winner / pass-fail
                                     v
                    +------------------------------------+
                    |  accept and return                   |
                    |  or reject and regenerate             |
                    |  or log for regression tracking        |
                    +------------------------------------+
```

## 8. Reference architecture: judge inline in an agent's control loop

Used where the judge sits inside the execution loop and can change what
happens next -- block a request, block an action, force a retry -- rather
than only scoring after the fact. This is the shape of `POC/AGENTIC_POC`.

```text
   Request ------> +--------------------------+
                    |  Input guardrail judge    |----> block / flag
                    |  (screens before anything |      (stops here,
                    |   else runs)               |       never reaches
                    +-------------+--------------+       the agent)
                                  | allow
                                  v
                    +--------------------------+
                    |  Agent: resolves static    |
                    |  resource data and/or       |
                    |  calls a business tool       |
                    +-------------+--------------+
                                  | retrieved data
                                  v
                    +--------------------------+
                    |  Draft answer generated     |
                    +-------------+--------------+
                                  | (query, data, draft)
                                  v
                    +--------------------------+
                    |  Output accuracy judge      |
                    |  scores 1-10 against the     |
                    |  retrieved data                |
                    +-------------+--------------+
                        score >= threshold  |  score < threshold
                                  |          |
                                  v          v
                    +----------------+   +----------------------------+
                    | return answer   |   | retry: re-fetch data,       |
                    +----------------+   | regenerate, re-judge once     |
                                          +----------------------------+
```

The judges here are plain functions exposed as callable tools over
[Model Context Protocol](https://modelcontextprotocol.io) via
[FastMCP](https://github.com/jlowin/fastmcp), so any orchestrator, in any
language, can call the same evaluation logic without depending on this
repository's Python internals. See `DOCS/llm-slm-as-judge.md` Section 9.3
for why, in this repository, the calls to the judge tools are hardcoded
into the orchestrator's control flow rather than left for an agent to
decide at runtime whether to invoke them -- in short, a check that can be
skipped by the system under evaluation is not a reliable check.

---

## 9. What is in this repository

### `DOCS/llm-slm-as-judge.md`

The full research document. Covers everything summarized above in more
depth, plus:

- What "evals" means as a broader discipline, and how LLM-as-a-Judge fits
  into it as one grading method among several.
- Judging in agentic workflows -- eight concrete scenario types beyond
  simple output grading (tool-selection judging, pre-execution gating,
  groundedness checking, trajectory judging, tone refinement,
  task-completion judging, multi-agent critique loops, and input
  guardrails).
- The "judge-as-a-tool" pattern -- wrapper versus standalone MCP tool.
- A design-rationale section explaining why the agentic POC's judge calls
  are hardcoded pipeline stages, not agent-decided tool calls.

### `POC/GENERATIVE_POC/`

Two models -- Groq's `openai/gpt-oss-120b` (LLM) and a locally-run Ollama
`qwen3:0.6b` (SLM) -- answer the same fixed set of six varied prompts
(factual, math, coding, creative, summarization, instruction-following).
A third call, using the same Groq model as judge, performs a structured
pairwise comparison with position-bias mitigation (A/B order randomized
per prompt) and produces a scored, reasoned verdict. Every step is logged
and written to `POC/results.json` for independent verification.

### `POC/AGENTIC_POC/`

An insurance sales/service agent with:

- Static reference resources served over MCP (`insurance://types/{type}`
  and a file-backed `insurance://handbook`, per
  [FastMCP's resources documentation](https://gofastmcp.com/servers/resources)).
- Dynamic business tools (`get_policy`, `request_refund`,
  `create_policy`), simulated with no real side effects.
- An input guardrail judge (`judge_user_input`) that blocks prompt
  injection and process-bypass attempts before the agent acts.
- An output accuracy judge (`judge_agent_output`) that scores a draft
  answer's faithfulness to the data it was generated from, and triggers a
  retry -- re-fetch the data, regenerate, re-judge -- when the score falls
  below five.
- A Streamlit UI (`streamlit_app.py`) for interactively exercising every
  piece: browsing resources, testing the guardrail, running the full
  lookup-judge-retry flow, and calling business tools directly.

---

## 10. References

- Zheng, L. et al. (2023). *Judging LLM-as-a-Judge with MT-Bench and
  Chatbot Arena*. <https://arxiv.org/abs/2306.05685>
- LMSYS Chatbot Arena -- <https://chat.lmsys.org>
- OpenAI Evals -- <https://github.com/openai/evals>
- Model Context Protocol -- <https://modelcontextprotocol.io>
- FastMCP -- <https://github.com/jlowin/fastmcp>
- FastMCP resources -- <https://gofastmcp.com/servers/resources>
- Groq API docs -- <https://console.groq.com/docs>
- Ollama -- <https://github.com/ollama/ollama>
- LangChain structured output -- <https://python.langchain.com/docs/how_to/structured_output/>
