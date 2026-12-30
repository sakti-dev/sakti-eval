# sakti-evals

Pure-Blood, zero-FFI evaluation suites and benchmark adapters built on
`eval_trace` and `sakti_eval_sdk` from `sakti-blood-rewrite`.

## Layout

- `src/adapters/sakti_host.blood` — subprocess `EvalAgentRunner` and `Judge` calling `sakti-run`.
- `src/graders/dag.blood` — `CustomGrader` delegating Specify DAG checks to `sakti-run validate-dag`.
- `src/suites/` — `toolkit_api`, `skill_routing`, and `specify_dag_modes`.
- `src/cli/main.blood` — `sakti-eval` CLI (`run`, `replay`, `diff`, `inspect`).
- `harbor/sakti_agent.py` — thin Harbor / Terminal-Bench agent wrapper calling `sakti-run` with any runtime (`vibe` | `pi` | `codex`) and mode (`single` | `seq` | `dag` | `max`).

## Harbor / Terminal-Bench

```sh
PYTHONPATH=/path/to/sakti-evals/harbor \
harbor run \
  --dataset terminal-bench@2.0 \
  --agent-import-path sakti_agent:SaktiAgent \
  --model codex/gpt-5-codex \
  --agent-kwarg sakti_run_bin=/path/to/sakti-run \
  --agent-kwarg mode=dag \
  --agent-kwarg max_repairs=1
```

## Environment

- `SAKTI_RUN_BIN` — path to the headless `sakti-run` binary built from `host_blood.run_cli.main` (default: `sakti-run`).
- `SAKTI_BLOOD_CODEMODE_HELPER`, `SAKTI_BLOOD_MIGRATIONS_DIR`, `SAKTI_BLOOD_VIBE_BIN`, `SAKTI_PI_BIN`, `SAKTI_CODEX_BIN`, and provider API keys are forwarded into Harbor containers by `harbor/sakti_agent.py`.
