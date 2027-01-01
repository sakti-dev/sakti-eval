# 3_skills — Skill Routing Suites

Tests positive skill triggering and negative anti-overtrigger discipline.

## Files

1. `1_skill_routing.blood` (`--suite skill_routing`):
   - `blood_sql_positive`: loads `blood-troubleshoot` when encountering a matching diagnostic (requires `--live-reads` and `SAKTI_SKILLS_DIR` pointing at the skills directory containing `blood-troubleshoot/SKILL.md`).
   - `plain_math_negative`: skips `blood-troubleshoot` on an unrelated trivial question.
   - `codedb_known_snippet_negative`: skips built-in `codedb` skill and `codedb.context` when exact code is inline.

## Run

```sh
SAKTI_SKILLS_DIR=/path/to/sakti-blood-rewrite/.agents/skills \
sakti-eval run --suite skill_routing --live-reads --provider codex --model gpt-6-luna --thinking low --no-timeout --no-judge --tag skill-routing-luna6low
SAKTI_SKILLS_DIR=/path/to/sakti-blood-rewrite/.agents/skills \
sakti-eval run --suite skill_routing --live-reads --provider pi --model wireloop/glm-5.3-flash --no-timeout --no-judge --tag skill-routing-glm53f
```
