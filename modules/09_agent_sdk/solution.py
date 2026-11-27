"""Module 09 reference solution."""
import re
from pathlib import Path

from claude_agent_sdk import (AgentDefinition, ClaudeAgentOptions, HookMatcher,
                              create_sdk_mcp_server, tool)

REPO = Path(__file__).parents[2]


@tool("word_stats", "Count words, lines and characters of a text file in the repo.",
      {"path": str})
async def word_stats(args: dict) -> dict:
    p = (REPO / args["path"]).resolve()
    if not p.is_relative_to(REPO.resolve()) or not p.is_file():
        return {"content": [{"type": "text", "text": f"Error: no such file in repo: {args['path']}"}],
                "is_error": True}
    t = p.read_text()
    return {"content": [{"type": "text",
                         "text": f"words={len(t.split())} lines={len(t.splitlines())} chars={len(t)}"}]}


DANGEROUS = [
    r"\brm\s+-[a-z]*r[a-z]*f",
    r"\brm\s+-[a-z]*f[a-z]*r",
    r"curl[^|]*\|\s*(ba)?sh",
    r"\bmkfs\b",
]


def _deny(reason: str) -> dict:
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                   "permissionDecision": "deny",
                                   "permissionDecisionReason": reason}}


async def block_dangerous_bash(input_data: dict, tool_use_id, context) -> dict:
    name, args = input_data.get("tool_name"), input_data.get("tool_input", {})
    if name == "Bash":
        cmd = args.get("command", "")
        for pat in DANGEROUS:
            if re.search(pat, cmd):
                return _deny(f"blocked dangerous command (matched {pat!r})")
    if name in ("Write", "Edit") and str(args.get("file_path", "")).endswith(".env"):
        return _deny("writing .env files is not allowed")
    return {}


def build_options() -> ClaudeAgentOptions:
    return ClaudeAgentOptions(
        mcp_servers={"lab": create_sdk_mcp_server("lab", tools=[word_stats])},
        allowed_tools=["Read", "Grep", "Glob", "Bash", "mcp__lab__word_stats"],
        hooks={"PreToolUse": [HookMatcher(matcher="Bash|Write|Edit",
                                          hooks=[block_dangerous_bash])]},
        agents={"reviewer": AgentDefinition(
            description="Read-only code reviewer. Use to review a file for bugs and clarity.",
            prompt=("You are a senior reviewer. Read the file, list at most 5 concrete issues "
                    "ordered by severity, each with a one-line fix. Never edit files."),
            tools=["Read", "Grep"],
        )},
        skills="all",
        cwd=str(REPO),
        max_turns=15,
        max_budget_usd=1.0,
    )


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
