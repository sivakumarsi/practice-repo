# Module 07 — Multi-agent systems: orchestrator & workers

**Goal:** split work across agents with separate contexts, and know when *not* to.

## Concepts
**Why multiple agents?** Not "more brains" — **context isolation and parallelism.**
A worker can read 50 files in its own context and hand back a 200-word summary. The
orchestrator's context stays clean.

Common patterns (from simplest to most autonomous):
| Pattern | Shape | Use when |
|---|---|---|
| Prompt chaining | A → B → C, fixed | Steps known in advance |
| Routing | classify → specialised handler | Distinct input types |
| Parallelisation | fan-out N, then merge | Independent sub-tasks |
| **Orchestrator-workers** | lead agent delegates dynamically | Sub-tasks not known in advance |
| Evaluator-optimizer | generate ↔ critique loop | Clear quality criteria (Module 08) |

**Costs:** each agent re-reads its own context — multi-agent runs often use several
times the tokens. Coordination failures (duplicate work, lost details in summaries)
are the #1 bug. Start single-agent; split when context or latency forces you to.

**Design rules for delegation**
- Give the worker a **complete, self-contained brief** — it can't see your history.
- Give workers **fewer tools** than the lead (least privilege again).
- Ask for **compact, structured output**, and cap its size.
- Treat worker failure as data, not an exception.

## Exercise — `exercise.py`
1. `make_delegate_tool(...)` — a `delegate` tool that spins up a *fresh* sub-agent.
2. `fan_out(...)` — run several delegations in parallel, preserving order.

```bash
pytest modules/07_multi_agent
```
Live: `python modules/07_multi_agent/exercise.py` — a lead agent researches three
cities' facts in parallel workers and writes a comparison. Compare total tokens
against asking a single agent.

## Stretch
- Give workers a cheaper/faster model (`RealLLM(model="claude-haiku-5-5")`) and the
  lead the strongest. Measure quality vs cost.
- In Claude Code, sub-agents are markdown files in `.claude/agents/`. Write one
  (e.g. `test-runner`) and ask Claude Code to use it.
