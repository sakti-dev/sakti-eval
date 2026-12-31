---
name: codedb
description: Explore indexed repositories efficiently with Sakti's 6 CodeDB tools (context, explain, callpath, symbol, callers, outline). Use when locating unfamiliar behavior, tracing call chains, or inspecting symbol definitions and callers before reading narrow source ranges.
---

# CodeDB Search Playbook

Only six CodeDB tools exist in Code Mode: `codedb.context`, `codedb.explain`,
`codedb.callpath`, `codedb.symbol`, `codedb.callers`, and `codedb.outline`.
Do not call wire-only tools (`codedb.status`, `codedb.list_dir`, `codedb.read`,
`codedb.search`) or footer hints like `codedb_deps`.

## Progressive workflow

1. **No file or symbol yet:** call `codedb.context({ task, max_tokens: 2000 })`
   with one concrete question containing specific identifiers, routes, or error
   strings. Avoid generic words alone (like `render` or `description`), which
   pull unrelated matches.
2. **Follow returned symbols instead of broad grep:**
   - Need a symbol's definition **and** callers in one call → `codedb.explain({ name })`.
   - Need how symbol `A` reaches symbol `B` → `codedb.callpath({ from, to })`.
   - Need only definitions or only callers → `codedb.symbol` / `codedb.callers`.
   - Know the file path but not where inside it → `codedb.outline({ path })`.
3. **Verify in source narrowly:** call `workspace.read_text` (or `read`) with
   `offset` and `limit` for the exact line ranges CodeDB returned. Never read
   whole files when a range is already known.
4. **Skip `codedb.context` when the exact file and line range are already given:**
   read the range directly.

## Fallbacks

- If `codedb.context` returns `indexed: false` / `SnapshotLoadFailed`, stop
  calling `codedb.*` and switch straight to `workspace.search_text` /
  `workspace.read_text` (or `grep` / `find` / `ls`).
- On languages not parsed into the symbol graph (for example `.blood`),
  `codedb.context` may still return trigram sites while `codedb.explain` /
  `codedb.callpath` return 0 results — verify via `workspace.search_text` and
  `workspace.read_text` rather than retrying CodeDB.
