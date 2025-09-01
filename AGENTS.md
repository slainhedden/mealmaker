# AGENTS.md

> Quick guide for humans and coding agents working in this repo. Keep it simple, ship value, add tests.

## Purpose
- Generate a weekly meal plan and grocery list with a small, reliable backend.
- Prefer **deterministic code** over extra complexity. If a simple function solves it, do that first.

## Dev environment tips
- Use Python 3.12 with a virtual env:
  - `python3.12 -m venv .venv && source .venv/bin/activate`
  - `pip install -U pip`
- Keep dependencies minimal. Avoid vendoring large SDKs the runtime already provides.
- Small functions, clear module boundaries. Shared logic goes in a reusable package (e.g., a shared layer/module) instead of duplicating code in services.

## Build & run (common cases)
- Install Python deps (from the package/service folder):
  - `pip install -r requirements.txt`
- Run unit tests:
  - `pytest -q`
- If infrastructure is involved (CDK / TypeScript), install node deps in the infra folder:
  - `cd infra && npm i && npm run synth` (adjust as needed)

## Testing instructions
- Write tests for any behavior you change or add.
- Prefer **pure, deterministic** functions that are easy to unit test.
- Keep tests fast; avoid network calls. Mock I/O if needed.
- Typical commands:
  - Run all tests: `pytest -q`
  - Focus a test: `pytest -k "pattern"`
- Make sure the whole suite is green before pushing.

## Code style guidelines
- Be concise and explicit. Name things after what they do.
- Type hints are encouraged; keep interfaces small and clear.
- Handle errors explicitly; return actionable messages from failures.
- Don’t over-engineer. Start simple; extract abstractions only when duplication hurts.
- Keep modules single-purpose (e.g., nutrition math, pricing, mapping).
- Prefer data-driven configs (small JSON tables) over hard-coded logic when it improves clarity.

## Lightweight LLM guardrails (if you touch any prompts)
- Constrain outputs to a **clear JSON schema**.
- Treat model numbers as hints only; compute truth in code.
- Regenerate/fix **just the minimal piece** (not the whole plan) when something fails validation.

## Security & privacy
- No PII in logs. Redact user-provided text before storing.
- Keep secrets in a proper secret store; load at runtime, don’t commit them.
- Validate and sanitize all inputs at boundaries.

## Commits
- Small, focused commits with clear messages (what & why).
- If it changes behavior, include/adjust tests in the same PR/commit series.

## When in doubt
- Add a test that defines the expected behavior, then implement the simplest thing that makes it pass.
- Prefer deterministic functions over adding new runtime dependencies.
- Leave the code a little clearer than you found it.

## Nested AGENTS.md files
- Subprojects/packages can add their own `AGENTS.md` with extra local tips. The closest file to the code you’re editing takes precedence.
