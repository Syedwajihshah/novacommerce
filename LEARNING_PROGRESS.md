# GenAI & Agentic AI Mastery — Learning Progress

This file is the durable learning checkpoint for the NovaCommerce
AI Engineering & Agentic Systems Mastery program.

---

## Current position

**Last updated:** 2026-12-02
**Current stage:** Stage 1 — AI-native engineering + LLM application foundations
**Current day:** Day 3 — Streaming, retries, latency and cost
**Day status:** COMPLETE
**Overall active days completed:** 3 / 60
**Curriculum completion:** 5.00%
**Current project version:** V0 with the Day 3 streaming CLI merged
**Current Git branch:** main
**Latest implementation commit SHA:** 25895ff
**Implementation issue / PR:** Issue #7 closed, PR #8 merged
**Implementation merge commit SHA:** dd77351
**GitHub Project:** #2 — NovaCommerce Learning Roadmap, Issue #7 Done via Project automation

### Current focus

- Day 3 complete. Sync the checkpoint to Master and route to Day 4.

### Strongest current areas

- Bounded streaming retries and the decision to stop after partial output
- Measuring first-text and total latency separately
- Choosing a model using correctness, latency, and estimated cost

### Weakest / uncertain areas

- Define explicit pass criteria for harder planning cases.
- Non-streaming token usage and estimated cost are a deferred follow-up.

### Next exact action

- Paste the Day 3 MASTER SYNC BLOCK into 00 - Master Progress & Roadmap and type NEXT CHAT.

---

# Daily checkpoints

## Day 01 — Environment audit and repository contract

**Date:** 2026-10-12  
**Stage:** Stage 1 — AI-native engineering + LLM application foundations  
**Status:** COMPLETE

### 1. Concepts I can now explain

- Why Ubuntu's system Python should not be modified for project development
- How `uv` manages the project Python environment and dependencies
- Difference between `pyproject.toml`, `uv.lock`, and `.venv`
- How pytest discovers test files and test functions
- Purpose of `AGENTS.md`
- Difference between Codex, repository instructions, Git/GitHub, and application runtime
- Basic feature-branch → review → pull-request → merge workflow

### 2. What I implemented

- Bootstrapped the NovaCommerce Python package
- Configured Python 3.12 with `uv`
- Created `src/`, `tests/`, and `docs/decisions/`
- Added a pytest smoke test
- Added `.env.example` and Git secret-ignore rules
- Added repository-level `AGENTS.md`
- Added README and project metadata
- Created environment documentation and ADR-001
- Exercised Codex in read-only repository-inspection mode

### 3. Artifact / evidence produced

- `AGENTS.md`
- `.env.example`
- `README.md`
- `pyproject.toml`
- `uv.lock`
- `tests/test_smoke.py`
- `docs/environment.md`
- `docs/decisions/ADR-001-python-environment.md`
- GitHub Issue #1
- Pull Request #2

### 4. Evidence and measurements

**Tests:** `uv run pytest -q` → 1 passed  
**Application smoke check:** `uv run novacommerce` → `Hello from novacommerce!`  
**Git validation:** `git diff --check` → no errors  
**Repository state:** `main` synchronized with `origin/main`; clean working tree  
**GPU baseline:** NVIDIA GeForce RTX 2060, 6 GB VRAM  
**Project Python:** Python 3.12.15

### 5. Knowledge-check result

Questions/tasks I could answer:

- Why system Python and project Python should remain separate
- What `.venv` represents
- Difference between `pyproject.toml` and `uv.lock`
- What `uv add`, `uv add --dev`, `uv sync`, and `uv run` do
- How pytest finds `test_smoke.py`
- Why `AGENTS.md` exists
- Why Codex, Git/GitHub, repository instructions, and the runtime are separate layers

Questions/tasks I initially struggled with:

- Exact distinction between `pyproject.toml` and `uv.lock`
- pytest test discovery
- pytest output capture with `capsys`

These were remediated through explanation and hands-on examples.

### 6. Weaknesses / unresolved questions

- Reinforce dependency-resolution concepts through future dependency changes
- Reinforce pytest fixtures and discovery through additional tests

### 7. Important engineering decisions

- Keep Ubuntu system Python unchanged
- Use Python 3.12 for NovaCommerce
- Use `uv` for Python/environment/dependency management
- Keep dependencies isolated in `.venv`
- Use feature branches and PR-based delivery
- Use `AGENTS.md` as the repository contract for Codex
- Use only public or synthetic data

### 8. Technology freshness decisions

**Official docs checked:** Yes, before Stage 1  
**Recent UAE market signal checked:** Yes  
**Material change found:** No curriculum redesign required  
**Decision:** Continue with provider-neutral architecture, current Codex workflow, first-principles agent foundations, and production-oriented Git/quality practices.

### 9. Git / GitHub checkpoint

**Issue:** #1 — Day 1: Environment audit and repository contract  
**Branch:** `day1-repository-contract` — merged and deleted  
**Merge commit SHA:** `4409dcc`  
**PR:** #2 — merged into `main`  
**CI status:** Not configured yet; scheduled for a later curriculum stage
**GitHub Project:** #2 — NovaCommerce Learning Roadmap

### 10. Interview explanation

> Codex is a development assistant, while `AGENTS.md` defines how Codex should work inside this repository. Git tracks local code history and branches, while GitHub provides remote collaboration through issues, pull requests, and reviews. NovaCommerce itself is a separate application runtime and must not depend on Codex being present. Python dependencies are isolated using Python 3.12, `uv`, and a project-specific `.venv`.

### 11. Next exact action

- Run CHECKPOINT again, sync the COMPLETE result to Master, then use NEXT CHAT.

---


## Day 02 — LLM APIs and message/context model

**Date:** 2026-10-15
**Stage:** Stage 1 — AI-native engineering + LLM application foundations
**Status:** COMPLETE — implementation merged, knowledge check passed, and delivery evidence verified

### 1. Concepts I can now explain

- Each call receives the context explicitly supplied by the application.
- Structured output validates shape and types, not factual correctness.
- Protocol describes the provider contract; mypy checks annotated code.
- Mock and monkeypatch replace the external client during offline tests.
- Output-token limits cover generated reasoning and visible output.

### 2. What I implemented

- Settings loading with required environment variables and hidden key representation.
- LLMProvider Protocol and OpenAIProvider.
- Strict LLMAnswer schema.
- JSON CLI with client cleanup.
- Offline schema, configuration, provider and CLI tests.

### 3. Artifact / evidence produced

- config.py, schemas.py, llm.py and cli.py
- Updated CLI entry point, README and .env.example
- Eight offline tests
- Implementation commit eeae2ea
- GitHub Issue #4, closed and marked Done in Project #2
- PR #5, merged into main as d2fa4ca
- Progress evidence commit 9ac68b8

### 4. Evidence and measurements

- pytest: 8 passed, confirmed by learner.
- mypy: no issues, confirmed by learner.
- CLI --help: correct command wiring verified.
- Missing-policy live example: requested information with needs_more_information=true.
- Staged diff reviewed; whitespace check clean.
- PR #5 merged as d2fa4ca; Issue #4 closed automatically.
- Project #2 lists Day 2 as Done, verified from learner CLI output.
- Local main synchronized with origin/main at d2fa4ca with a clean working tree, verified from learner terminal output.
- Latency and cost measurements: not collected yet.

### 5. Knowledge-check result

- Passed after clarification.
- Informal understanding rating: 8/10.
- Corrected token-budget answer: 1024 minus 200 leaves 824 output tokens.

### 6. Weaknesses / unresolved questions

- Revisit static type checking versus runtime data validation.
- Reinforce token accounting through Day 3 measurements.

### 7. Important engineering decisions

- Keep configuration, schema, provider and CLI responsibilities separate.
- Return the validated LLMAnswer from the provider.
- Keep default tests offline by replacing the external API client.
- Select the model through environment configuration.

### 8. Technology freshness decisions

- Stage 1 freshness baseline is recorded in Day 1.
- No additional technology decision was made during this checkpoint.

### 9. Git / GitHub checkpoint

**Issue:** #4 — Day 2: LLM APIs and message/context model
**Implementation branch:** day2-llm-client — merged into main
**Implementation commit:** eeae2ea
**Progress evidence commit:** 9ac68b8
**Project:** #2 — NovaCommerce Learning Roadmap; Issue #4 status Done
**PR:** #5 — merged into main
**Merge commit:** d2fa4ca
**Issue state:** #4 closed as completed
**CI:** Not configured; validation performed locally

### 10. Interview explanation

> The CLI loads configuration, constructs a provider and supplies instructions and input to the model. The provider returns a Pydantic-validated answer. That validation checks the response structure, while semantic correctness requires separate evaluation. Offline tests replace the external client and exercise our actual application logic.

### 11. Next exact action

- Paste the final MASTER SYNC BLOCK into Master, then type NEXT CHAT to route to Day 3 — Streaming, retries, latency and cost.

---

## Day 03 — Streaming, retries, latency and cost

**Date:** 2026-12-02  
**Stage:** Stage 1 — AI-native engineering + LLM application foundations  
**Status:** COMPLETE

### 1. Concepts I can now explain

- A stream can be retried once after a timeout before any text is forwarded. A timeout after partial text ends the request with a stream interruption.
- First-text latency measures when output starts. Total latency measures when the validated answer is ready and includes any retry delay.
- The SDK reports input and output token usage. An estimated cost combines those counts with the supplied rates.
- A model needs to pass the task checks before latency and cost drive selection.

### 2. What I implemented

- Opt-in streaming in the CLI with one application-owned timeout retry and a 250 ms delay. SDK retries are disabled.
- Final answer validation, token usage from the completed stream, and CLI metrics for status, latency, usage, and estimated cost.
- A repeatable CLI benchmark for five models on three synthetic refund cases.

### 3. Artifact / evidence produced

- `src/novacommerce/llm.py`, `src/novacommerce/cli.py`, and `tests/test_llm.py`
- `scripts/benchmark_llm.py`
- Implementation [PR #8](https://github.com/Syedwajihshah/novacommerce/pull/8) and [Issue #7](https://github.com/Syedwajihshah/novacommerce/issues/7)

### 4. Evidence and measurements

- Offline suite: 13 passed, including the three timeout cases and the streaming usage callback assertion.
- Local type check: mypy reported no issues in the five application source files.
- Live verification covered completed streaming requests and CLI failure metrics for a blank prompt rejected locally.
- Benchmark: 15/15 calls completed and passed their checks across eligible, ineligible, and missing-age cases. Each model ran once per case with standard uncached prices checked on 2026-12-02.

| Model | Passed | Failures | Median first text (ms) | Median total (ms) | Input / output tokens | Estimated cost (USD) | Median output tokens/s |
|---|---:|---:|---:|---:|---:|---:|---:|
| gpt-6-luna | 3/3 | 0 | 1,420.10 | 1,521.17 | 361 / 236 | 0.00015410 | 51.1 |
| gpt-6.1-terra | 3/3 | 0 | 1,563.01 | 1,903.62 | 361 / 182 | 0.00127100 | 30.1 |
| gpt-6.1-sol | 3/3 | 0 | 1,858.14 | 2,461.72 | 361 / 130 | 0.00202200 | 20.2 |
| gpt-6.2-sol | 3/3 | 0 | 1,195.88 | 1,558.83 | 403 / 103 | 0.00183600 | 23.1 |
| gpt-6.2-astra | 3/3 | 0 | 2,373.52 | 2,707.01 | 403 / 95 | 0.00702400 | 11.3 |

- Output tokens/s uses reported output tokens divided by full request time. Luna was the lowest-cost model and had the shortest median total time in this run. The results cover these three refund cases and one run per model per case.

### 5. Knowledge-check result

- Passed after correcting the partial-output timeout case. The learner explained how `output_started` stops a retry after text is visible.
- The learner selected Luna based on the refund benchmark and prioritized answer correctness when evaluating harder tasks.

### 6. Weaknesses / unresolved questions

- For harder planning tasks, specify concrete pass conditions before running latency and cost comparisons.
- Deferred review finding: a successful non-streaming request with `--metrics` reports `null` for token counts and estimated cost because the non-streaming path skips the usage callback. [Review comment](https://github.com/Syedwajihshah/novacommerce/pull/8#discussion_r4761490030)

### 7. Important engineering decisions

- Keep timeout retry ownership in the provider and keep streaming text and metrics on stderr with validated final JSON on stdout.
- Leave absent usage and cost as `null`. Treat cost as an estimate at the supplied rates.

### 8. Technology freshness decisions

- Verified the OpenAI streaming error and usage contracts and checked the model rates used by the benchmark.

### 9. Git / GitHub checkpoint

- Issue #7 was added to Project #2 and moved to In Progress before the implementation branch was created.
- `day3-streaming-retries` implementation commit `25895ff` merged into `main` through PR #8 as `dd77351`.
- Issue #7 closed automatically. GitHub recorded the Project automation status change after closure and reports Done. [Status event](https://api.github.com/repos/Syedwajihshah/novacommerce/issues/events/37886823390)
- Validation was performed locally. GitHub listed zero CI checks for the PR.

### 10. Interview explanation

> The CLI forwards streamed text as it arrives and returns the final answer after schema validation. We allow one timeout retry before any text goes out. After partial output, we stop to avoid appending a fresh response to an unfinished one. We measure latency and usage, then compare models on identical tasks with correctness checks and estimated cost.

### 11. Next exact action

- Paste the Day 3 MASTER SYNC BLOCK into 00 - Master Progress & Roadmap and type NEXT CHAT.

---

# Stage gates

| Stage | Days | Topic | Result |
|---|---:|---|---|
| 1 | 1–5 | AI-native engineering + LLM application foundations | NOT STARTED |
| 2 | 6–10 | Local models, embeddings and semantic search | NOT STARTED |
| 3 | 11–15 | Vector databases and search engineering | NOT STARTED |
| 4 | 16–20 | Production-minded RAG | NOT STARTED |
| 5 | 21–25 | Tools and agents from first principles | NOT STARTED |
| 6 | 26–30 | Agent SDK patterns and guardrails | NOT STARTED |
| 7 | 31–35 | LangGraph orchestration | NOT STARTED |
| 8 | 36–40 | Model Context Protocol (MCP) | NOT STARTED |
| 9 | 41–45 | Memory and multi-agent systems | NOT STARTED |
| 10 | 46–50 | Evals, observability, safety and reliability | NOT STARTED |
| 11 | 51–55 | Production engineering and cloud readiness | NOT STARTED |
| 12 | 56–60 | Capstone, portfolio and interview readiness | NOT STARTED |
