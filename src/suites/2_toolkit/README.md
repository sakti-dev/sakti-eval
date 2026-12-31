# 2_toolkit — Code Mode Toolkit Suites

Tests whether Code Mode `api()` / `tool_search` definitions guide models cleanly without schema errors or undeclared tool calls.

## Files

1. `1_toolkit_api.blood` (`--suite toolkit_api`):
   - `edit_tool`: discovers and invokes `workspace.read_text` then `workspace.edit_text`.
   - `search_before_edit_negative`: refuses undeclared tools (e.g. `bash`) outside the turn grant.
2. `2_codedb.blood` (`--suite toolkit_codedb`):
   - `codedb_context_to_explain_chain`: symptom-only query chains `codedb.context` → `codedb.explain` → narrow `workspace.read_text`.
   - `codedb_explain_known_symbol`: exact symbol lookup uses 1-shot `codedb.explain`.
   - `codedb_callpath_between_symbols`: A → B flow uses `codedb.callpath`.
   - `codedb_skip_when_path_known`: exact file + line range reads directly without `codedb.context`.
   - `codedb_fallback_when_unindexed`: falls back cleanly from `indexed: false` to `workspace.search_text` / `workspace.read_text`.
3. `3_edit_modes.blood` (`--suite toolkit_edit_modes`, real temp-dir sandbox via `fixtures/edit_modes/`):
   - `hashline_tab_replace`: anchored `read` → `hashline_edit` on duplicate tab-indented lines.
   - `hashline_insert_delete`: `PUT >N:` + `CUT N.=M` in one `hashline_edit` call.
   - `edit_whitespace_fallback`: forced `edit` after default anchored `read` to measure gutter leaks and tab preservation (and whether `format: "raw"` is actually used).
   - `apply_patch_multi_file`: 2-file `apply_patch` after anchored `read`.
   - `edit_vs_workspace_disambiguation`: prefers `hashline_edit` when canonical trio and `workspace.*` are both granted.
4. `4_edit_hard.blood` (`--suite toolkit_edit_hard`, real temp-dir sandbox via `fixtures/edit_hard/`):
   - 12 head-to-head cases (4 hard scenarios × `hashline_edit` / `edit` / `apply_patch`):
     - `dup_blocks_*`: 5 identical error blocks in one file; update only Gamma and Epsilon.
     - `escaping_tabs_*`: regex literal + backslashes + mixed quotes + tabs + template literal.
     - `far_apart_large_*`: 262-line repetitive file with 3 far-apart hunks.
     - `multi_file_3_*`: 3 files with identical `validateTenant()` boilerplate.

## Run

```sh
sakti-eval run --suite toolkit_api --provider codex --model <model-slug> --tag toolkit-v0
sakti-eval run --suite toolkit_codedb --provider codex --model <model-slug> --tag codedb-no-skill
sakti-eval run --suite toolkit_codedb --skill-dir skills/codedb/v1 --provider codex --model <model-slug> --tag codedb-v1-skill
sakti-eval run --suite toolkit_edit_modes --provider pi --model wireloop/glm-5.3-flash --no-timeout --no-judge --tag edit-modes-glm53
sakti-eval run --suite toolkit_edit_hard --provider pi --model wireloop/glm-5.3-flash --no-timeout --no-judge --tag edit-hard-glm53
```
