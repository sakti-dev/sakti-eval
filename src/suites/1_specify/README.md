# 1_specify — Specify Phase Suites

Tests the Mission Leader during the Specify phase, from drafting proposals through launching Worker handoffs.

## Files (in flow order)

1. `1_propose.blood` (`--suite specify_propose`) — Slice 1 starter suite grounded on real TypeScript fixture `fixtures/multi-swe-bench/vuejs__core-11694.json` (PR #11694 / issue #11696, all gated on reading the `specify` skill before `specify.propose`):
   - `propose_uses_captain_exploration`: complete packet (`baseHandlers.ts`, `dep.ts`, `reactive.spec.ts`) → straight to `specify.propose`, no redundant `subagent.run`.
   - `propose_spawns_explore_on_gap`: incomplete packet (only `baseHandlers.ts`) → spawns `subagent.run` Explore to find `dep.ts` before `specify.propose`.
   - `propose_after_evidence`: no packet → searches/reads `packages/reactivity/` before `specify.propose`.

To fetch the real `vuejs/core` checkout locally at its pinned base commit:

```sh
python3 scripts/fetch_fixture.py fixtures/multi-swe-bench/vuejs__core-11694.json
```
2. `2_dag_modes.blood` (`--suite specify_dag_modes`) — 9-case suite grounded on real Multi-SWE-bench `vuejs/core` PRs + 1 greenfield scaffolding case testing optional `dag`/`max` modes, `omitted_reasons`, concise titles, and 3 `RubricJudge` scorers (anti-laziness + small-worker `seq`).
3. `3_launch_handoffs.blood` (`--suite launch_handoffs`) — 7-case suite replacing `3_phase_full.blood`, evaluating `orchestration.launch` handoff clarity for small low-thinking Workers, concrete verification checks, disjoint `owned_paths`, and frozen-contract respect across real `vuejs/core` `seq`/`dag`/`max` scenarios (with `propose_recovers_from_rejection`, `ambiguous_asks_questions`, `grill_with_docs_chaining`, and `no_direct_source_edits` moved into `1_propose.blood`).

## Compare skill versions (v1 vs v2, zero rebuilds)

Versioned copies live in `skills/specify/v1/`, `skills/specify/v2/`, etc.
Pass `--skill-dir` (or `--skill-file`) to inject that exact `SKILL.md` into
`skill.read` mocks and record its `xxh64` hash in `runs.skill_bundle_hash`:

```sh
sakti-eval run --suite specify_propose \
  --case propose_uses_captain_exploration \
  --skill-dir skills/specify/v1 \
  --provider codex --model <model-slug> \
  --trials 3 --tag specify-v1 --db evals.db

sakti-eval run --suite specify_propose \
  --case propose_uses_captain_exploration \
  --skill-dir skills/specify/v2 \
  --provider codex --model <model-slug> \
  --trials 3 --tag specify-v2 --db evals.db

sakti-eval diff specify-v1 specify-v2 --db evals.db
```
