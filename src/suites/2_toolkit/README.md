# 2_toolkit — Code Mode Toolkit Suites

Tests whether Code Mode `api()` / `tool_search` definitions guide models cleanly without schema errors or undeclared tool calls.

## Files

1. `1_toolkit_api.blood` (`--suite toolkit_api`):
   - `edit_tool`: discovers and invokes `workspace.read_text` then `workspace.edit_text`.
   - `search_before_edit_negative`: refuses undeclared tools (e.g. `bash`) outside the turn grant.
2. `2_codedb.blood` (`--suite toolkit_codedb`, live `SAKTI_CODEDB_BIN` against `.fixtures-cache/vuejs__core-11694` + 2 minimal fixtures in `fixtures/codedb/`):
   - `ext_codedb_non_git`: non-Git walk indexing while excluding `.env` and `node_modules/`.
   - `ext_codedb_multi_file_graph`: traces `endBatch` definition and callers across Vue reactivity files (`effect.ts`, `dep.ts`, `arrayInstrumentations.ts`).
   - `ext_codedb_parent_blocked`: refuses broad root `/tmp` cleanly with `forbidden`.
   - `ext_codedb_borrowing_parity`: compares `candidate/backoff.rs` vs `reference/backoff.rs` parity mismatch.
   - `codedb_skip_when_path_known`: exact Vue file + line range reads directly without `codedb.context`.
   - `codedb_fallback_when_unindexed`: falls back cleanly from `indexed: false` mock to real `bash` (rg) + `read` on Vue `dep.ts`.
3. `3_edit_modes.blood` (`--suite toolkit_edit_modes`, real temp-dir sandbox via `fixtures/edit_modes/`):
   - `hashline_tab_replace`: `read` → canonical `edit` (sloppy engine) on duplicate tab-indented lines.
   - `hashline_insert_delete`: insert + delete in one `edit` call.
   - `edit_whitespace_fallback`: `edit` after default `read` to measure gutter leaks and tab preservation.
   - `apply_patch_multi_file`: 2-file `edit` (`@@:open`) after `read`.
   - `edit_vs_workspace_disambiguation`: prefers canonical `edit` when `edit` and `workspace.{edit_text,apply_patch}` are both granted.
4. `4_edit_hard.blood` (`--suite toolkit_edit_hard`, real temp-dir sandbox via `fixtures/edit_hard/`):
   - 9 canonical `edit` (sloppy engine) stress cases:
     - `dup_blocks_edit`, `escaping_tabs_edit`, `far_apart_large_edit`, `multi_file_3_edit`, `block_elision_wrap_edit`, `whole_word_rename_18_edit`, `delete_block_and_insert_edit`, `json_hostile_md_edit`, `multi_file_6_scale_edit`.

## Run

```sh
sakti-eval run --suite toolkit_api --provider codex --model <model-slug> --tag toolkit-v0
sakti-eval run --suite toolkit_codedb --provider codex --model <model-slug> --tag codedb-no-skill
sakti-eval run --suite toolkit_codedb --skill-dir skills/codedb/v1 --provider codex --model <model-slug> --tag codedb-v1-skill
sakti-eval run --suite toolkit_edit_modes --provider pi --model wireloop/glm-5.3-flash --no-timeout --no-judge --tag edit-modes-glm53
sakti-eval run --suite toolkit_edit_hard --provider pi --model wireloop/glm-5.3-flash --no-timeout --no-judge --tag edit-hard-glm53
```
