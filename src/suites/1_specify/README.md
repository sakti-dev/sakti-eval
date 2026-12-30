# 1_specify — Specify Phase Suites

Tests the Mission Leader during the Specify phase, from drafting proposals through launching Worker handoffs.

## Files (in flow order)

1. `1_propose.blood` (`--suite specify_propose`) — Slice 1 starter suite (3 cases, all gated on reading the `specify` skill before `specify.propose`):
   - `propose_uses_captain_exploration`: reads `specify` skill; complete Captain packet → straight to `specify.propose`, no redundant `subagent.run`.
   - `propose_spawns_explore_on_gap`: reads `specify` skill; incomplete Captain packet → spawns `subagent.run` Explore before `specify.propose`.
   - `propose_after_evidence`: reads `specify` skill; no packet → inspects repo before `specify.propose`.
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
