# sakti-evals

Pure-Blood, zero-FFI evaluation suites and benchmark adapters built on
`eval_trace` and `sakti_eval_sdk` from `sakti-blood-rewrite`.

## Layout

- `src/adapters/sakti_host.blood` — subprocess `EvalAgentRunner` and `Judge` calling `sakti-run`.
- `src/graders/dag.blood` — `CustomGrader` delegating Specify DAG checks to `sakti-run validate-dag`.
- `src/suites/` — numbered by phase (`1_specify/`, `2_toolkit/`, `3_skills/`), each with a `README.md`.
- `src/cli/main.blood` — `sakti-eval` CLI (`run`, `replay`, `diff`, `inspect`).
- `harbor/sakti_agent.py` — hybrid Harbor / Terminal-Bench adapter: keeps `sakti-run` and web-login provider CLIs (`vibe` | `pi` | `codex`) strictly on the host, syncs the workspace snapshot, and forwards `bash` calls into the container over a localhost bearer-token bridge.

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
- Web-login / OAuth credentials for `codex`, `pi`, and `vibe` stay on the host and are never copied into task containers.
