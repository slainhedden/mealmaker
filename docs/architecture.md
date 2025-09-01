## Overview

**Product:** AI meal + grocery planner for the college/gym crowd.
**Goal:** Generate a 7-day plan that hits user macros and budget, with a consolidated grocery list and simple export/print.
**Principle:** Creativity from the LLM; **math, pricing, and validation are deterministic**.

## High-level Architecture
```
Frontend (Next.js, Vercel)
    │  POST /plans (survey payload)
    ▼
API Gateway (HTTP API)
    │
    ├── CreatePlan (Lambda, Python) → Start Step Functions execution (idempotent)
    └── GetPlan    (Lambda, Python) → Return status + artifacts (plan/groceries/price)
    │
    ▼
    Step Functions (Standard)
    ├─ PrepareSpec      (Lambda)   # compute targets, filter ingredient index
    ├─ PlanAndFix       (Lambda)   # per-meal LLM generation + deterministic verify/auto-tune
    ├─ MapGroceries     (Lambda)   # deterministic consolidation → packs → aisles
    ├─ PriceEstimate    (Lambda)   # static price table → line items + totals
    └─ PersistArtifacts (Lambda)   # mark READY, store S3 keys
```

## Data & Storage
* **DynamoDB**
  * `Plans` (PK: `request_id`): status, constraints, targets, attempt\_count, cost\_cents\_accum, S3 keys.
  * (`Users` table optional for later.)
* **S3 (private)**
  * `plans/{request_id}/plan.json` — final week plan (meals, macros).
  * `plans/{request_id}/grocery.json` — grouped by aisle with pack sizes.
  * `plans/{request_id}/price.json` — line items + estimated total.
  * `plans/{request_id}/rollups.json` — daily + weekly macro rollups.
  * `plans/{request_id}/prompts/*` — optional prompt logs (no PII).
* **Lambda Layer (`MealCoreLayer`)**
  * Shared Python modules: nutrition, groceries, price, verify, catalog loader.
  * Default catalogs (ingredient ontology, pack rules, price index).
* **Secrets Manager**
  * e.g., `/mealplanner/openai` if not using Bedrock.

## Deterministic Core (why this is reliable)
* **Ingredient ontology**: LLM must choose from whitelisted `item_key`s with base units (`g`, `ml`, `piece`).
* **We compute** all macros, unit conversions, and prices from the catalog—never trust LLM-provided numbers.
* **Verifier** enforces time caps, diet flags, gear, budget ±8%, calorie window, and protein floor.
* **Micro-loop** regenerates or auto-tunes **one meal** at a time to avoid waste.

## API Contracts
* **POST `/plans`** → `{ request_id, user_profile, constraints }` → starts execution, returns `{ request_id, status_url }`.
* **GET `/plans/{request_id}`** → while running: `{ status }`; when ready: `{ plan, grocery, price, rollups }` (or signed URLs).

## Environments & Deployment
* **Stacks:** `dev` (destroyable), `prod` (retain data).
* **CI/CD:** GitHub Actions OIDC → `cdk synth/deploy`.
* **ARM64** Lambdas, Python 3.12. Exclude `boto3` in bundles.

## Observability & Ops
* Structured JSON logs with `request_id`, attempts, token costs.
* X-Ray enabled for Lambdas + SFN.
* Alarms: SFN failures, planner duration p95, cost guard tripped.

## Safety & Legal
* No medical advice; allergen detection **not guaranteed** (disclaimer shown in UI).
* No PII stored beyond optional email; prompts logged without PII.

