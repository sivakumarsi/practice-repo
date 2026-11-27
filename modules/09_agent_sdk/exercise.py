"""Module 09 exercise: Claude Agent SDK."""
import re
from pathlib import Path

from claude_agent_sdk import (AgentDefinition, ClaudeAgentOptions, HookMatcher,
                              create_sdk_mcp_server, tool)

REPO = Path(__file__).parents[2]


# TODO 1: implement the handler. Return MCP-style content:
#   {"content": [{"type": "text", "text": "words=<n> lines=<n> chars=<n>"}]}
# On a missing file return the same shape with an error message and "is_error": True.
@tool("word_stats", "Count words, lines and characters of a text file in the repo.",
      {"path": str})
async def word_stats(args: dict) -> dict:
    raise NotImplementedError("TODO")


DANGEROUS = [
    r"\brm\s+-[a-z]*r[a-z]*f",      # rm -rf, rm -fr ...
    r"\brm\s+-[a-z]*f[a-z]*r",
    r"curl[^|]*\|\s*(ba)?sh",       # curl ... | sh
    r"\bmkfs\b",
]


# TODO 2: a PreToolUse hook.
# input_data has "tool_name" and "tool_input".
#  - Bash whose tool_input["command"] matches any DANGEROUS pattern  -> deny
#  - Write/Edit whose tool_input["file_path"] ends with ".env"        -> deny
#  - anything else -> return {} (no opinion)
# Deny shape:
#   {"hookSpecificOutput": {"hookEventName": "PreToolUse",
#                           "permissionDecision": "deny",
#                           "permissionDecisionReason": "<why>"}}
async def block_dangerous_bash(input_data: dict, tool_use_id, context) -> dict:
    raise NotImplementedError("TODO")


# TODO 3: build the options.
#  - mcp_servers={"lab": create_sdk_mcp_server("lab", tools=[word_stats])}
#  - allowed_tools must include "Read", "Grep", "Glob", "Bash" and the MCP tool, whose
#    full name is "mcp__lab__word_stats"
#  - hooks={"PreToolUse": [HookMatcher(matcher="Bash|Write|Edit", hooks=[block_dangerous_bash])]}
#  - agents={"reviewer": AgentDefinition(description=..., prompt=..., tools=["Read", "Grep"])}
#    (a READ-ONLY code reviewer - least privilege)
#  - skills="all"  (loads .claude/skills, e.g. agentlab-coach)
#  - cwd=str(REPO), max_turns=15, max_budget_usd=1.0
def build_options() -> ClaudeAgentOptions:
    raise NotImplementedError("TODO")


if __name__ == "__main__":
    import sys

    import anyio
    from claude_agent_sdk import AssistantMessage, ResultMessage, TextBlock, ToolUseBlock, query

    async def main():
        prompt = " ".join(sys.argv[1:]) or "Use word_stats on README.md"
        async for msg in query(prompt=prompt, options=build_options()):
            if isinstance(msg, AssistantMessage):
                for b in msg.content:
                    if isinstance(b, TextBlock):
                        print(b.text)
                    elif isinstance(b, ToolUseBlock):
                        print(f"→ {b.name}({b.input})")
            elif isinstance(msg, ResultMessage):
                print(f"\n[{msg.subtype}] turns={msg.num_turns} cost=${msg.total_cost_usd or 0:.4f}")

    anyio.run(main)
