## Technical Architecture (MVP)

**Overview**
The Nutrition Assistant App is a **graph-style multi-agent workflow** orchestrated by **AWS Strands**.
It ingests **user input via CLI**, computes macro targets deterministically, uses an **LLM agent** for recipe planning, and then passes results through deterministic modules for budgeting, pantry reconciliation, validation, and export.

**Core Components**

* **CLI Intake (`cli/intake.py`)**: Interactive questionnaire, validates inputs, persists to SQLite, and passes to workflow.
* **Macro Calculator (`core/macro.py`)**: Deterministic TDEE + macro math.
* **Recipe Planner (Strands agent, `agents/recipe_planner.py`)**: Given targets, constraints, and seed recipes, outputs 7-day plan.
* **Budgeter (`core/budget.py`)**: Sums ingredient needs, rounds to packages, applies prices, proposes minimal swaps if over budget.
* **Pantry Reconciler (`core/pantry.py`)**: Deducts pantry stock, recomputes grocery list.
* **Validator (`core/validate.py`)**: Ensures macros ±8%, budget ±5%, time caps, and allergen avoidance. Proposes minimal patches if violated.
* **Exporter (`core/export.py`)**: Emits artifacts: JSON plan, grocery list, validator report, and markdown summary.
* **Database (`db/sqlite`)**: Stores profiles, runs, cached recipes, and price tables.

**Agent Workflow (Strands graph)**

```
Intake → Macro Calculator → Recipe Planner → Budgeter → Pantry Reconciler → Validator → Exporter
```

---

## Sequence Flow

### 1. User Intake

* CLI prompts user for: profile, goals, strictness, budget, pantry, meal strategy.
* Inputs validated into **Pydantic models** → stored in SQLite (`profiles`, `runs`).

### 2. Macro Calculation

* Macro Calculator computes daily protein/fat/carbs/kcal.
* Splits across meals (default 25/35/40; leftovers mode bumps dinner).

### 3. Recipe Planning (LLM Agent)

* Planner agent receives `Targets`, `Constraints`, and `seed_recipes.json`.
* Produces 7-day `PlanDay[]` referencing recipe IDs.
* If macros can’t be hit, synthesizes **new recipes** (≤8 ingredients, ≤time caps) and returns them with per-serving macros.
* Newly synthesized recipes cached in `recipes` table for reuse.

### 4. Budgeting

* Budgeter aggregates ingredient demands across plan.
* Maps to package sizes (from `data/package_sizes.json`).
* Computes cost using `prices.json` (region-specific).
* If over budget: proposes swaps (e.g., salmon → chicken).

### 5. Pantry Reconciliation

* Subtracts pantry items.
* Re-rounds packages and costs.
* Logs adjustments.

### 6. Validation

* Checks: macro error ±8%, budget ±5%, time caps, allergen exclusion.
* If fail: outputs `patches[]` (≤2 modifications).
* Directs workflow to re-invoke Recipe Planner or Budgeter.

### 7. Export

* Writes JSON artifacts (`plan.json`, `groceries.json`, `report.json`).
* Creates Markdown summary (`summary.md`) with daily plan + grocery list.
* Saves under `/runs/{timestamp}/`.

---

## Implementation Considerations

### Orchestration

* **AWS Strands**: use `Graph` to define nodes. One LLM agent (Recipe Planner). All others deterministic Python nodes.
* **Retry policy**: Only Validator triggers selective re-runs. Otherwise, fail fast and log.
* **Strict schemas**: Each node input/output validated by Pydantic.

### Data Persistence

* **SQLite** from day one:

  * `profiles` (user inputs),
  * `recipes` (seed + generated),
  * `prices` (by region),
  * `runs` (plan/grocery/report snapshots).
* Benefits: future-proof for multi-user without rewriting code.

### Observability

* **Langfuse** wraps all Strands agent calls.
* Store per-node input/output JSON in `/runs/{timestamp}/` for reproducibility.

### Testing

* **Unit**: `macro.py`, `budget.py`, `pantry.py`, `validate.py`.
* **Schema**: enforce JSON validity for Recipe Planner outputs.
* **Snapshot**: fixed profile → stable weekly plan/groceries within tolerances.
* **E2E**: CLI run populates `/runs/{ts}/`.

### Error Handling

* Validation failures: propose minimal patches.
* Schema violations from LLM: reject and re-request.
* Missing price/recipe data: default gracefully, log warnings.

### Performance

* MVP target: end-to-end ≤5 minutes.
* LLM latency: only in Recipe Planner.
* Future: substitute cheaper/smaller models for Budgeter or Exporter if needed.

---

## Sequence Diagram (Simplified)

```mermaid
sequenceDiagram
    participant U as User (CLI)
    participant I as Intake
    participant M as Macro Calculator
    participant R as Recipe Planner (Agent)
    participant B as Budgeter
    participant P as Pantry Reconciler
    participant V as Validator
    participant E as Exporter

    U->>I: Provide profile, goals, constraints, pantry, budget
    I->>M: Validated UserProfile
    M->>R: Macro targets
    R->>B: Weekly Plan (PlanDay[])
    B->>P: Grocery list + costs
    P->>V: Adjusted list (pantry subtracted)
    V->>V: Validate macros, budget, time, allergens
    alt Pass
        V->>E: Validated plan + grocery list + report
        E->>U: JSON + Markdown summary
    else Fail
        V->>R/B: Minimal patches + re-run
    end
```

---

## MVP Boundaries

**In scope**

* Single-user CLI.
* Omnivore only (vegetarian/vegan later).
* Weekly budget in USD.
* Pantry reconciliation.
* Langfuse tracing.
* SQLite persistence.

**Out of scope (future)**

* Store-specific scraping.
* Supplements & hydration planning.
* Multi-user profiles with auth.
* UI (web/mobile).
* Cloud deployment.