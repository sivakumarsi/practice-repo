# Module 03 — The agent loop (the most important module)

> An **agent** is an LLM using tools in a loop, deciding for itself what to do next,
> until the task is done.

That's it. Every framework (Claude Agent SDK, Managed Agents, LangGraph, ...) is
this loop plus conveniences. Build it yourself once and frameworks stop being magic.

```
            ┌──────────────────────────────────────────┐
 task ──►   │ call model(messages, tools)              │
            │   stop_reason == "tool_use"?  ── yes ──► run tools, append
            │        │ no                              │ results, loop
            │        ▼                                 │
            │   end_turn → return answer               │
            │   max_tokens / refusal → stop & report   │
            │   pause_turn → append & continue         │
            └──────────────────────────────────────────┘
```

## Concepts
- **Workflow vs agent.** A workflow is code-driven (you decide the steps). An agent is
  model-driven (it decides). Use agents only when the steps can't be specified up
  front — they cost more and are harder to test.
- **Always bound the loop** (`max_turns`). Runaway loops burn money.
- **Handle every `stop_reason`.** Silent failure modes:
  - `max_tokens` — output truncated; tool inputs may be incomplete. Don't run them.
  - `refusal` — model declined; content may be partial. Report it.
  - `pause_turn` — a server-side tool needs another round; append and resend.
- **Observability.** Log every step. Agents fail in surprising ways; traces are how you debug.

## Exercise — `exercise.py`
Implement `run_agent(...)` returning an `AgentResult`. The tests drive it with
scripted model responses covering: single answer, multi-step tool use, parallel tool
calls, every stop reason, and the turn limit.

```bash
pytest modules/03_agent_loop
```

## Try it live
```bash
python modules/03_agent_loop/exercise.py "What is 17.5% of 2340, and how many words are in your answer?"
```
Watch the trace: you'll see Claude plan, call tools, read results and answer.

## Stretch
- Count total input/output tokens across the run and estimate cost.
- Compare with the SDK's built-in loop: `client.beta.messages.tool_runner(...)` with
  `@beta_tool` functions. What does it give you? What control do you lose?
