# Meal Planner MVP

AI meal + grocery planner for the college/gym crowd. You give us your goal (cut/maintain/bulk), weekly budget, diet prefs, and time/gear. We return a 7-day plan with macros, a consolidated grocery list, and a print-friendly view.

**Principle:** the model is creative, but **math, pricing, and validation are deterministic**.

---

## Status

* **Phase 1 — Foundations** (repo scaffold, shared Python lib, infra shell)
* Phase 2 — Vertical slice (end-to-end with a stub planner)
* Phase 3 — Intelligence (constrained Chef + per-meal verify/tune)

Project board lives in GitHub Projects (columns: Todo / In progress / Done).

---

## Quick start (dev)

Prereqs:

* **Python 3.12**
* (Later) Node 18+ for infra; not needed yet.

Setup:

```bash
# create a virtual env
python3.12 -m venv .venv
source .venv/bin/activate
pip install -U pip pytest
```

Run tests:

```bash
pytest -q
```

That’s it for now. We’ll add install commands per package as files land.

---

## What we’re building (one paragraph)

* **Input:** 60-sec survey (goal, budget, diet, time caps, gear, lunch mode).
* **Output:** 7-day plan (dinner → optional leftovers lunch), per-day macros + weekly rollup, grocery list grouped by aisle with an estimated total.
* **How:** an LLM proposes recipes using a **whitelisted ingredient index**; our code computes macros, grocery packs, and price. We verify time, gear, diet, budget, and macro targets. If one meal fails, we fix/regenerate **that meal only**.

---

## Repo structure (what’s coming)

```
docs/                 # architecture notes, LLM context, AGENTS.md
layers/mealcore/      # shared Python package (deterministic math + catalogs)
services/             # Lambda handlers (API, planning, groceries, pricing)
infra/                # AWS CDK (buckets, tables, API, Step Functions)
data-seed/            # tiny ingredient catalog + price index (v1)
tests/                # pytest for mealcore
```

We’re starting **Layer-only** for catalogs (no S3/SSM overrides yet). If we need more flexibility later, we’ll add it.

---

## Development style

* Keep it **simple and deterministic**. If a small function solves it, do that first.
* Small, focused modules. Shared logic lives in `layers/mealcore`.
* Write tests for what you change. Keep tests fast (no network).
* No PII in logs. Secrets live in a secret store (not in code).

See `AGENTS.md` for quick tips and `docs/llm_project_context.md` for background.

---

## Safety disclaimers

* Not medical or dietary advice.
* Allergen handling isn’t guaranteed; users should verify ingredients.

---

## Contributing

* Open a small issue, keep the PR tight, and include/adjust tests.
* Use clear commit messages (what + why).
* Read `AGENTS.md` before you start.

---

## License

TBD.

---

## Contact

Open an issue for bugs/ideas. For anything else, ping the maintainers in this repo.
