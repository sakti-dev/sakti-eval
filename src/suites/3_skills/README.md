# 3_skills — Skill Routing Suites

Tests positive skill triggering and negative anti-overtrigger discipline.

## Files

1. `1_skill_routing.blood` (`--suite skill_routing`):
   - `blood_sql_positive`: loads `blood-troubleshoot` when encountering a matching diagnostic.
   - `plain_math_negative`: skips `blood-troubleshoot` on an unrelated trivial question.

## Run

```sh
sakti-eval run --suite skill_routing --provider codex --model <model-slug> --tag skills-v0
```
