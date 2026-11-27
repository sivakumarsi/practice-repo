# Module 09 — The Claude Agent SDK: a production harness

**Goal:** stop writing the loop. Use the same harness that powers Claude Code, and
customise it with tools, hooks, sub-agents and skills.

## Concepts
You've now built every piece by hand: loop (03), guardrails (04), memory/context (05),
skills (06), sub-agents (07). The **Claude Agent SDK** (`pip install claude-agent-sdk`)
packages all of that — plus built-in Read/Write/Edit/Bash/Grep/WebSearch tools,
automatic context compaction and sessions:

```python
from claude_agent_sdk import query, ClaudeAgentOptions
async for msg in query(prompt="Find TODOs in this repo",
                       options=ClaudeAgentOptions(allowed_tools=["Read", "Grep"])):
    print(msg)
```

| You built... | SDK equivalent |
|---|---|
| `run_agent` loop | `query()` / `ClaudeSDKClient` |
| tool schemas + dispatcher | `@tool` + `create_sdk_mcp_server` (in-process MCP server) |
| `guard()` policy | `allowed_tools`, `disallowed_tools`, `permission_mode`, `can_use_tool` |
| pre-tool checks | **hooks**: `PreToolUse`, `PostToolUse`, `Stop`, ... |
| `delegate` tool | `agents={"name": AgentDefinition(...)}` sub-agents |
| skill loader | `.claude/skills/*/SKILL.md` + `skills="all"` |
| `max_turns` | `max_turns`, `max_budget_usd` |

**Map of the Anthropic agent stack**
- **Messages API + your loop** (Modules 01–08): max control, you host everything.
- **Tool Runner** (`client.beta.messages.tool_runner`): SDK runs the loop for *your* tools.
- **Claude Agent SDK** (this module): Claude Code's full harness as a library; you host it.
- **Managed Agents** (Anthropic-hosted, beta): Anthropic runs the loop *and* the sandbox;
  persisted, versioned agent configs; sessions you stream. The natural next step for
  production — see "Where next" in the root README.

## Exercise — `exercise.py`
The pieces are pure functions so they're testable offline:
1. `word_stats` — a custom tool with `@tool` (returns MCP content).
2. `block_dangerous_bash` — a `PreToolUse` hook that denies `rm -rf`, `curl | sh`, and
   writes to `.env`.
3. `build_options()` — wire it all into `ClaudeAgentOptions`: custom MCP server,
   hook, a `reviewer` sub-agent, skills, limits.

```bash
pytest modules/09_agent_sdk
```

## Try it live (needs the `claude` CLI and an API key)
```bash
python modules/09_agent_sdk/exercise.py "Count the words in modules/01_first_call/README.md, then ask the reviewer subagent to review modules/03_agent_loop/solution.py"
```
Try to make it run `rm -rf /tmp/x` and watch your hook block it.

## Stretch
- Add a `PostToolUse` hook that logs every tool call to `audit.log` (observability).
- Use `ClaudeSDKClient` for a multi-turn chat that keeps its session.
- Set `max_budget_usd=0.50` and give it a huge task. What happens?
