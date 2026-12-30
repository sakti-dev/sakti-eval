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
2. `2_dag_modes.blood` (`--suite specify_dag_modes`) — `seq`, `dag`, and `max` orchestration validation and parallel width.
3. `3_phase_full.blood` (`--suite specify_phase`) — full 15-case suite adding clarify-vs-proceed, `$grill-with-docs` skill chaining, revision preservation, read-only discipline, and `orchestration.launch` handoff quality.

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
