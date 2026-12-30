# sakti-evals

Pure-Blood, zero-FFI evaluation suites and benchmark adapters built on
`eval_trace` and `sakti_eval_sdk` from `sakti-blood-rewrite`.

## Layout

- `src/adapters/sakti_host.blood` — subprocess `EvalAgentRunner` and `Judge` calling `sakti-run`.
- `src/graders/dag.blood` — `CustomGrader` delegating Specify DAG checks to `sakti-run validate-dag`.
- `src/suites/` — `toolkit_api`, `skill_routing`, and `specify_dag_modes`.
- `src/cli/main.blood` — `sakti-eval` CLI (`run`, `replay`, `diff`, `inspect`).
- `harbor/sakti_agent.py` — thin Harbor / Terminal-Bench agent wrapper calling `sakti-run`.

## Environment

- `SAKTI_RUN_BIN` — path to the headless `sakti-run` binary built from `host_blood.run_cli.main` (default: `sakti-run`).
- `BLOOD_PKG_ALLOW_LOCAL=1` — required only while `package.blood` pins `file://` URLs; remove once switched to `https://`.
