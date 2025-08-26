## Phase 0 — Repo bootstrap

\[ ] **1. Initialize repo + tooling**

* Create `/app`, `/tests`, `/runs/.gitkeep`, `/data`, `/db`, `/cli`, `/app/{agents,core,models}`.
* Add `requirements.txt` with: `pydantic`, `sqlmodel`, `typer`, `pytest`, `black`, `ruff`, `strands-agents`.
* Pin Python 3.11+ in docs.
* DoD: `pip install -r requirements.txt` succeeds; repo structure committed.

\[ ] **2. Code quality configs**

* Add configs for `black` and `ruff`.
* Line length 100; exclude `/runs` from linting.
* DoD: `black . && ruff .` passes.

---

## Phase 1 — Data models & DB

\[ ] **3. Define core Pydantic models (`app/models/`)**

* `UserProfile`, `Constraints`, `Budget`, `PantryItem`, `Targets`, `Recipe`, `PlanDay`, `Plan`, `GroceryListItem`, `Report`.
* Enforce units and `additionalProperties=False`.
* DoD: Models import; sample JSON validates.

\[ ] **4. SQLite schema + helpers (`app/db/` or `app/models/db.py`)**

* Tables: `profiles`, `recipes`, `prices`, `pantry_items`, `runs`.
* CRUD helpers.
* DoD: Pytest fixture can round-trip a row.

\[ ] **5. Seed data files (`/data`)**

* `seed_recipes.json` (\~15 recipes with per-serving macros).
* `prices/generic_us.json`; `package_sizes.json`.
* DoD: JSONs load + validate.

\[ ] **6. DB loaders (`app/core/bootstrap.py`)**

* Load recipes + prices.
* Idempotent.
* DoD: DB populated, rerun = no-op.

---

## Phase 2 — Deterministic core

\[ ] **7. Macro calculator (`app/core/macro.py`)**

* Mifflin–St Jeor + activity factor.
* Protein 2.0 g/kg BW, fat ≥0.7 g/kg, carbs remainder.
* Per-meal split 25/35/40; bump dinner if leftovers mode.
* DoD: Returns `Targets`.

\[ ] **8. Macro unit tests (`tests/test_macro.py`)**

* Cases for cut/recomp/bulk + leftovers.
* DoD: All pass.

\[ ] **9. Recipe macro helpers (`app/core/recipes.py`)**

* Compute per-day macros from meals.
* Aggregate ingredient totals.
* DoD: Validates via tests.

\[ ] **10. Recipe helpers tests (`tests/test_recipes.py`)**

* Sum macros; invalid inputs fail.
* DoD: All pass.

---

## Phase 3 — Intake & persistence

\[ ] **11. CLI intake (`cli/intake.py`)**

* Typer prompts for profile, goal, strictness, budget, pantry, strategy, time caps.
* DoD: Returns validated Pydantic objects.

\[ ] **12. Save profile & pantry**

* Persist to DB + JSON snapshot under `/runs/{ts}/input.json`.
* DoD: Rows created; snapshot exists.

\[ ] **13. Intake validation tests (`tests/test_intake_validation.py`)**

* Range checks + unit validation.
* DoD: Pass.

---

## Phase 4 — Planner agent (AWS Strands)

\[ ] **14. Strands graph scaffold (`app/agents/graph.py`)**

* Nodes: Macro → Recipe → Budget → Pantry → Validate → Export.
* Accepts `run_id`.
* DoD: Graph runs (no-ops ok).

\[ ] **15. Planner schema & prompt (`app/agents/recipe_planner.py`)**

* Strict JSON schema: PlanDay\[], new\_recipes\[].
* Prompt includes constraints, time caps, diet, “prefer existing recipes.”
* DoD: LLM call returns valid JSON.

\[ ] **16. Structured-output enforcement (`app/agents/validators.py`)**

* Parse with Pydantic; retry on schema violation.
* DoD: Returns valid `Plan` or error.

\[ ] **17. New recipe caching**

* Insert validated new recipes into DB.
* DoD: Cache grows; dedup works.

\[ ] **18. Planner tests (`tests/test_planner_schema.py`)**

* Mock LLM return; assert schema + caching.
* DoD: Pass.

---

## Phase 5 — Budget & Pantry

\[ ] **19. Budgeter (`app/core/budget.py`)**

* Aggregate ingredients, map to packages, compute costs.
* Minimal swaps if over budget.
* DoD: Returns `GroceryListItem[]` + total.

\[ ] **20. Budget tests (`tests/test_budget.py`)**

* Aggregation, rounding, cost, swaps.
* DoD: Pass.

\[ ] **21. Pantry reconciler (`app/core/pantry.py`)**

* Subtract pantry items.
* Re-round packages + costs.
* DoD: Updated list + cost.

\[ ] **22. Pantry tests (`tests/test_pantry.py`)**

* Partial/full coverage; mismatched units error.
* DoD: Pass.

---

## Phase 6 — Validation & Export

\[ ] **23. Validator (`app/core/validate.py`)**

* Macro ±8%, budget ±5%, time caps, allergen check.
* If fail: ≤2 patches + rerun node.
* DoD: Returns `Report`.

\[ ] **24. Validator tests (`tests/test_validate.py`)**

* Macro/budget/time/allergen cases.
* DoD: Pass.

\[ ] **25. Exporter (`app/core/export.py`)**

* Emit `plan.json`, `groceries.json`, `report.json`, `summary.md`.
* Save under `/runs/{ts}/`.
* DoD: Files exist + parse.

\[ ] **26. Export tests (`tests/test_export.py`)**

* Files written; markdown includes sections.
* DoD: Pass.

---

## Phase 7 — End-to-end

\[ ] **27. Run pipeline CLI (`cli/run_pipeline.py`)**

* Orchestrate intake → all nodes → artifacts.
* Flags: `--rerun-from={node}`, `--region`, `--run-id`.
* DoD: Produces full `/runs/{ts}/`.

\[ ] **28. E2E test (`tests/test_e2e.py`)**

* Sample profile; assert macro ±8%, budget ±5%.
* DoD: Pass.