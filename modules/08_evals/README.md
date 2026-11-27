# Module 08 — Evals: how you know your agent works

**Goal:** stop vibe-checking. Measure.

## Concepts
Agents are non-deterministic and fail in long, branching ways. Professionals ship
agent changes the way they ship code: **against a test suite** — an *eval*.

- **Outcome graders** — did the final answer meet the bar? (contains X, matches JSON
  schema, unit tests pass, an LLM-judge says yes against a rubric)
- **Trajectory graders** — *how* did it get there? (called the right tool, didn't call
  the dangerous one, stayed under N turns/tokens)
- **Trials** — run each case several times. Report pass rate per case; a case that
  passes 3/5 is a flaky case and a real bug.
- **LLM-as-judge** — use a model to grade fuzzy qualities. Give it a *specific rubric*,
  ask for a verdict token (PASS/FAIL), and spot-check it against human labels.
- **Start small:** 10–20 real cases beats 1,000 synthetic ones. Add a case for every bug.

## Exercise — `exercise.py`
1. Graders: `contains_all`, `used_tool`, `did_not_use_tool`, `within_turns`.
2. `llm_judge(llm, rubric)` — a grader backed by a model.
3. `run_suite(agent, cases, trials)` → per-case pass rates + overall score.

```bash
pytest modules/08_evals
```
Live: `python modules/08_evals/exercise.py` evaluates the Module 03 agent with the
Module 02 tools. Then change the system prompt or tool descriptions and re-run —
that's **hill-climbing**: every change judged by the numbers.

## Stretch
- Add an "evaluator-optimizer" loop: generate → judge → feed critique back → retry
  until PASS or 3 attempts.
- Track cost per case (`result.messages` + usage) — an agent that's 2% better and 5×
  pricier may not be better.
