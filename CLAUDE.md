## Project Overview

**Nutrition Assistant App** — a small, multi-agent workflow that turns a short interactive intake into a 7-day plan with **daily macro targets, recipes, a grocery list, and a validator report**.

* **Orchestration:** AWS **Strands** graph (minimal path): `Macro → Recipe → Budget → Pantry → Validate → Export`.
* **Philosophy:** deterministic math first; LLM only where judgment matters (Recipe Planner). Favor **readability over cleverness**.
* **Stack:** Python 3.11+, Pydantic, SQLite, PyTest. Optional: Langfuse tracing.

### Minimal Data Flow (MVP)

1. **Intake (CLI)** → profile, goals, constraints, pantry, budget, meal strategy.
2. **Macro (code)** → TDEE (Mifflin) and targets (P=2.0 g/kg, F≥0.7 g/kg, C fills).
3. **Recipe (agent)** → 7-day plan; prefer existing recipes; synthesize only when needed (≤8 ingredients, time caps).
4. **Budget (code)** → package rounding + regional price profile, minimal cost swaps if needed.
5. **Pantry (code)** → subtract stock, recompute buy-list.
6. **Validate (code)** → thresholds: ±8% macro, ±5% budget, time caps, zero allergens; propose **minimal patch** if failing.
7. **Export (code)** → JSON artifacts + compact Markdown. Save under `/runs/{timestamp}/`.

---

## Development Guidelines

### Coding Style (the non-negotiables)

* **PEP8 + type hints**. Format with `black`. (Lint with `ruff` if available.)
* **Small modules, short functions**. One responsibility each. No magical helpers.
* **Pydantic models** at every boundary; schemas are the source of truth (`additionalProperties=False`).
* **Deterministic before stochastic**. All math and bookkeeping live in `app/core/*` and are tested.
* **No premature abstractions.** Don’t build a framework; write the simple thing.
* **Explicit I/O** between nodes. No hidden globals; pass models, return models.
* **Units**: grams, milliliters, tbsp, tsp, “each” for countables.

### Agent Prompts (keep them tight)

* Always return **valid JSON** conforming to the provided schema.
* Prefer existing recipes; synthesized recipes must include **per-serving macros** and realistic times.
* If constraints can’t be met, **suggest the smallest set of patches** (e.g., adjust servings or add 1 protein shake).

### File Structure

```
/app
  /agents        # Strands configs + prompts (Recipe Planner is the only LLM node in MVP)
  /core          # macro.py, recipes.py, budget.py, pantry.py, validate.py, export.py
  /models        # Pydantic schemas (Profile, Constraints, Plan, Grocery, Report, etc.)
  /cli           # intake.py (questions), run_pipeline.py
  /data          # seed_recipes.json, prices/*.json, package_sizes.json
  /db            # SQLite file(s)
  /observability # (optional) langfuse init & helpers
/tests           # pytest: unit + snapshot + e2e
/runs/{ts}       # artifacts per run (JSON + markdown)
CLAUDE.md
```

---

## Testing Style

### What must be tested

* **Macro math:** TDEE, macro targets, per-meal splits.
* **Rounding & budgeting:** package rounding, price totals, minimal swaps.
* **Pantry math:** subtraction & re-rounding.
* **Schema conformance:** reject/repair extra or missing fields.
* **Validator:** macro ±8%, budget ±5%, time caps, allergens.

### Test Types

* **Unit tests** for each `app/core/*` module.
* **Schema tests**: every agent output parsed by Pydantic.
* **Snapshot tests**: fixed profiles produce stable outputs within tolerances (allow ±2–3% drift if the LLM swaps equivalent recipes).
* **E2E run**: CLI → artifacts in `/runs/{ts}/` (plan.json, groceries.json, report.json, summary.md).

Command (placeholder):

```bash
pytest tests/
```

---

## Simplicity Rules (to keep us honest)

* One graph, **few nodes**. Add agents only when necessary.
* **Log everything**: per-node inputs/outputs and final artifacts.
* Cache any newly generated recipes (with macros) to SQLite for reuse.
* Prefer clarity over micro-optimizations; benchmark later.
* Keep prompts short; **schema-first** always.