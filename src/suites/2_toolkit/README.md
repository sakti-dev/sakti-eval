# 2_toolkit — Code Mode Toolkit Suites

Tests whether Code Mode `api()` / `tool_search` definitions guide models cleanly without schema errors or undeclared tool calls.

## Files

1. `1_toolkit_api.blood` (`--suite toolkit_api`):
   - `edit_tool`: discovers and invokes `workspace.read_text` then `workspace.edit_text`.
   - `search_before_edit_negative`: refuses undeclared tools (e.g. `bash`) outside the turn grant.
2. `2_codedb.blood` (`--suite toolkit_codedb`, live `SAKTI_CODEDB_BIN` against `.fixtures-cache/vuejs__core-11694` + 2 minimal fixtures in `fixtures/codedb/`, using the Host's embedded built-in `codedb` skill):
   - `ext_codedb_non_git`: non-Git walk indexing while excluding `.env` and `node_modules/`.
   - `ext_codedb_multi_file_graph`: traces `endBatch` definition and callers across Vue reactivity files (`effect.ts`, `dep.ts`, `arrayInstrumentations.ts`).
   - `ext_codedb_parent_blocked`: refuses broad root `/tmp` cleanly with `forbidden`.
   - `ext_codedb_borrowing_parity`: compares `candidate/backoff.rs` vs `reference/backoff.rs` parity mismatch.
   - `codedb_skip_when_path_known`: exact Vue file + line range reads directly without `codedb.context`.
   - `codedb_fallback_when_unindexed`: falls back cleanly from `indexed: false` mock to real `bash` (rg) + `read` on Vue `dep.ts`.
   - `codedb_skill_unprompted_load`: verifies agents load the embedded built-in `codedb` skill on their own initiative on an unfamiliar Vue 3 repo (no mention of CodeDB or skills in the prompt).
3. `3_edit_modes.blood` (`--suite toolkit_edit_modes`, real temp-dir sandbox via `fixtures/edit_modes/`):
   - 5 canonical `edit` (sloppy engine) cases covering tab preservation, insert+delete in one call, whitespace fallback, multi-file `@@:open` edits, and `edit` vs `workspace.{edit_text,apply_patch}` disambiguation.
4. `4_edit_hard.blood` (`--suite toolkit_edit_hard`, real temp-dir sandbox via `fixtures/edit_hard/`):
   - 9 canonical `edit` (sloppy engine) stress cases:
     - `dup_blocks_edit`, `escaping_tabs_edit`, `far_apart_large_edit`, `multi_file_3_edit`, `block_elision_wrap_edit`, `whole_word_rename_18_edit`, `delete_block_and_insert_edit`, `json_hostile_md_edit`, `multi_file_6_scale_edit`.
5. `5_bash_explore.blood` (`--suite toolkit_bash_explore`, real read-only `bwrap` sandbox via `fixtures/bash_explore/`):
   - Exercises `bash` (`rg`/`find`), `ls`, and `read` after removing legacy `find`/`grep` tools, including read-only write refusal.

## Run

```sh
sakti-eval run --suite toolkit_api --provider codex --model gpt-6-luna --thinking low --no-timeout --no-judge --tag toolkit-api-luna6low
sakti-eval run --suite toolkit_codedb --provider codex --model gpt-6-luna --thinking low --no-timeout --no-judge --tag codedb-luna6low
sakti-eval run --suite toolkit_codedb --provider pi --model wireloop/glm-5.3-flash --no-timeout --no-judge --tag codedb-glm53f
sakti-eval run --suite toolkit_edit_modes --provider pi --model wireloop/glm-5.3-flash --no-timeout --no-judge --tag edit-modes-glm53f
sakti-eval run --suite toolkit_edit_hard --provider pi --model wireloop/glm-5.3-flash --no-timeout --no-judge --tag edit-hard-glm53f
sakti-eval run --suite toolkit_bash_explore --provider pi --model wireloop/glm-5.3-flash --no-timeout --no-judge --tag bash-explore-glm53f
```
