"""Module 05 exercise: memory & context."""
import copy
import json
from pathlib import Path

CLEARED = "[tool result cleared to save context]"


class MemoryStore:
    TOOLS = [
        {"name": "remember",
         "description": ("Save a durable fact about the user or task for future sessions "
                         "(preferences, names, decisions). Overwrites the same key."),
         "input_schema": {"type": "object",
                          "properties": {"key": {"type": "string"}, "value": {"type": "string"}},
                          "required": ["key", "value"]}},
        {"name": "recall",
         "description": "Search saved memories. Empty query returns everything.",
         "input_schema": {"type": "object", "properties": {"query": {"type": "string"}},
                          "required": ["query"]}},
        {"name": "forget", "description": "Delete a memory by key.",
         "input_schema": {"type": "object", "properties": {"key": {"type": "string"}},
                          "required": ["key"]}},
    ]

    def __init__(self, path: str | Path):
        self.path = Path(path)

    def _load(self) -> dict:
        return json.loads(self.path.read_text()) if self.path.exists() else {}

    def _save(self, data: dict) -> None:
        self.path.write_text(json.dumps(data, indent=2, sort_keys=True))

    def run_tool(self, name: str, input: dict) -> str:
        """TODO:
        remember -> store key/value, return "saved <key>"
        recall   -> lines "key: value" for entries where query (case-insensitive)
                    appears in key OR value, sorted by key; "no memories" if none
        forget   -> delete; return "forgot <key>" or "no such key"
        """
        raise NotImplementedError("TODO")

    def as_system_prompt(self) -> str:
        """TODO: return a block to append to the system prompt, e.g.
        "Known facts about the user:\n- key: value\n..." or "" if empty.
        (Pre-loading memories is the simplest form of retrieval.)"""
        raise NotImplementedError("TODO")


def _is_tool_result(block) -> bool:
    return isinstance(block, dict) and block.get("type") == "tool_result"


def trim_old_tool_results(messages: list, keep_last: int = 2) -> list:
    """TODO: return a deep copy where every tool_result block EXCEPT the newest
    `keep_last` has its content replaced with CLEARED.
    Keep the block itself (and its tool_use_id) - removing it breaks the API contract.
    Hint: copy.deepcopy, then walk messages collecting tool_result dicts.
    """
    raise NotImplementedError("TODO")


def estimate_tokens(messages: list) -> int:
    """TODO: ~ len(json.dumps(messages, default=str)) // 4"""
    raise NotImplementedError("TODO")


if __name__ == "__main__":
    import sys
    from agentlab.llm import RealLLM
    from agentlab.loop import run_agent

    mem = MemoryStore(Path(__file__).parent / "memory.json")
    system = ("You are a personal assistant with long-term memory. Save durable facts "
              "the user tells you.\n\n" + mem.as_system_prompt())
    r = run_agent(RealLLM(), " ".join(sys.argv[1:]) or "What do you know about me?",
                  MemoryStore.TOOLS, mem.run_tool, system=system, trace=print)
    print(r.text)
