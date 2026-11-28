# AgentLab — learn agents, skills & agentic AI by building them

A hands-on curriculum. Every module has a short concept read, an `exercise.py` with
`TODO`s, **offline tests** (no API key needed — a scripted fake model drives your
code), a `solution.py` for when you're stuck, and a "try it live" step against real
Claude.

## Setup
```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...        # only needed for the "live" steps
pytest modules/00_python_warmup -x   # start here if Python feels shaky
SOLUTION=1 pytest                   # sanity check: all reference solutions pass
```
Live runs use `claude-opus-5-5` by default; override with `AGENTLAB_MODEL=...`.

## Path
| # | Module | You build | Core idea |
|---|---|---|---|
| 00 | [Python warm-up](modules/00_python_warmup) | tiny functions, loops, dicts, a class | just the Python this course uses |
| 01 | [First call](modules/01_first_call) | a stateful chat over a stateless API | messages, content blocks, `stop_reason` |
| 02 | [Tools](modules/02_tools) | tool schemas + a safe dispatcher | the tool_use → tool_result contract |
| 03 | [**Agent loop**](modules/03_agent_loop) | the loop itself | an agent = LLM + tools + loop |
| 04 | [Guardrails](modules/04_guardrails) | sandbox, allow/ask/deny, redaction | least privilege, prompt injection |
| 05 | [Memory & context](modules/05_memory_context) | long-term memory, context trimming | context engineering |
| 06 | [**Skills**](modules/06_skills) | a skill loader + your own skills | progressive disclosure |
| 07 | [Multi-agent](modules/07_multi_agent) | orchestrator → parallel workers | context isolation |
| 08 | [Evals](modules/08_evals) | graders, LLM-judge, trial runner | measure, don't vibe-check |
| 09 | [Agent SDK](modules/09_agent_sdk) | hooks, custom tools, sub-agents | a production harness |
| 10 | [Capstone](modules/10_capstone) | a real agent of your choice + eval | putting it together |

Budget ~1–2 hours per module. Do them in order — later modules reuse earlier ideas
(`agentlab/loop.py` is the reference Module 03 loop so later modules don't depend on
your version).

## How to learn from this
1. **Read** the module README (10 min).
2. **Predict** what the tests check before reading them.
3. **Implement** until `pytest modules/<module>` is green. Resist `solution.py` for 20 min.
4. **Run it live** and read the trace. This is where intuition comes from.
5. **Do one Stretch item.** That's where the expertise is.
6. **Log it** in [`PROGRESS.md`](PROGRESS.md) with one sentence on what surprised you.

Stuck? In Claude Code, ask *"coach me on module 03"* — the repo's
[`agentlab-coach`](.claude/skills/agentlab-coach/SKILL.md) skill gives hints, not answers.
(It's also a worked example for Module 06.)

## Layout
```
agentlab/            shared: LLM wrapper (RealLLM / FakeLLM), reference loop, test loader
modules/NN_*/        README.md · exercise.py · solution.py · test_mNN.py
.claude/skills/      a real Claude Code skill
```
