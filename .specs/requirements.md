## User Stories & Acceptance Criteria (EARS style)

### 1. User Inputs

* **U1**: *When* a user starts the app, *the system shall* ask for body specifications (age, sex, height, weight, optional body fat%).

  * **Acceptance**: Data stored in `UserProfile` schema, validated for units and ranges.

* **U2**: *When* a user provides a goal (cut/recomp/bulk), *the system shall* calculate calorie deltas accordingly.

  * **Acceptance**: Calorie target adjusted by −20% (cut), +0–5% (recomp), +10% (bulk).

* **U3**: *When* a user provides lifestyle info, *the system shall* ask for activity level (sedentary, light, moderate, active).

  * **Acceptance**: Macro Calculator uses Mifflin-St Jeor + activity factor.

* **U4**: *When* a user configures diet style (omnivore; vegetarian later), *the system shall* respect the constraint in recipe generation.

  * **Acceptance**: Planner produces zero meals violating diet type.

* **U5**: *When* a user specifies dislikes/allergens, *the system shall* exclude those items from recipes.

  * **Acceptance**: Validator fails if a disallowed ingredient appears.

* **U6**: *When* a user selects meal strategy (cook all vs. time-saver), *the system shall* apply that strategy to the weekly plan.

  * **Acceptance**: Time-saver = dinners reused as next-day lunch ≥80% of the week.

* **U7**: *When* a user specifies weekly budget, *the system shall* target the plan within ±5%.

  * **Acceptance**: Grocery list estimated cost ∈ \[budget−5%, budget+5%].

* **U8**: *When* a user specifies pantry items, *the system shall* subtract those from the grocery list.

  * **Acceptance**: Pantry stock is not double-counted in final grocery list.

---

### 2. Core Functions

* **F1**: *When* user inputs are complete, *the system shall* compute daily macros.

  * **Acceptance**: Protein = 2.0 g/kg BW, Fat ≥ 0.7 g/kg BW, Carbs = remainder.

* **F2**: *When* daily macros are computed, *the system shall* generate a 7-day plan with 3 meals/day.

  * **Acceptance**: Each day has ≥3 meals, with per-day macro totals within ±8%.

* **F3**: *When* recipes are assigned, *the system shall* estimate cooking times per meal.

  * **Acceptance**: All meals respect max time caps (B10/L15/D30 minutes).

* **F4**: *When* a weekly plan is generated, *the system shall* aggregate ingredients and apply package rounding.

  * **Acceptance**: All quantities map to real-world package sizes.

* **F5**: *When* plan costs exceed budget, *the system shall* propose minimal swaps (cheaper protein/carb equivalents).

  * **Acceptance**: Swaps reduce cost within tolerance while preserving macro validity.

* **F6**: *When* plan, pantry, and budget are reconciled, *the system shall* validate outputs.

  * **Acceptance**: Report includes macro error %, budget delta, and any constraint violations.

---

### 3. Outputs

* **O1**: *When* validation succeeds, *the system shall* export:

  * `plan.json` (7-day plan)
  * `groceries.json` (buy-list with packages, costs)
  * `report.json` (macro/budget deltas, violations)
  * `summary.md` (human-readable weekly plan + grocery list)

* **O2**: *When* validation fails, *the system shall* output minimal patches and the node to re-run.

  * **Acceptance**: Patches are concrete and ≤2 modifications per failure.

---

### 4. Constraints

* **C1**: *The system shall* keep all LLM exchanges schema-bounded (JSON, `additionalProperties=false`).
* **C2**: *The system shall* run end-to-end within 5 minutes for a full 7-day plan.
* **C3**: *The system shall* cache newly generated recipes in SQLite with per-serving macros.
* **C4**: *The system shall* save every run in `/runs/{timestamp}/` and log agent I/O via Langfuse.

---

### 5. Non-Functional

* **N1**: *The system shall* be coded in Python 3.11+, Pydantic models for schemas, SQLite persistence.
* **N2**: *The system shall* use PyTest for testing: unit, schema, snapshot, e2e.
* **N3**: *The system shall* follow PEP8 + type hints + `black` formatting.
* **N4**: *The system shall* log agent runs, inputs, outputs, and final artifacts.
* **N5**: *The system shall* prefer deterministic logic over stochastic models except where unavoidable (Recipe Planner).