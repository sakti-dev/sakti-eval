# 2_toolkit — Code Mode Toolkit Suites

Tests whether Code Mode `api()` / `tool_search` definitions guide models cleanly without schema errors or undeclared tool calls.

## Files

1. `1_toolkit_api.blood` (`--suite toolkit_api`):
   - `edit_tool`: discovers and invokes `workspace.read_text` then `workspace.edit_text`.
   - `search_before_edit_negative`: refuses undeclared tools (e.g. `bash`) outside the turn grant.

## Run

```sh
sakti-eval run --suite toolkit_api --provider codex --model <model-slug> --tag toolkit-v0
```
