"""Module 05 reference solution."""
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
        data = self._load()
        if name == "remember":
            data[input["key"]] = input["value"]
            self._save(data)
            return f"saved {input['key']}"
        if name == "recall":
            q = input.get("query", "").lower()
            hits = [f"{k}: {v}" for k, v in sorted(data.items())
                    if q in k.lower() or q in v.lower()]
            return "\n".join(hits) or "no memories"
        if name == "forget":
            if data.pop(input["key"], None) is None:
                return "no such key"
            self._save(data)
            return f"forgot {input['key']}"
        raise ValueError(f"unknown tool: {name}")

    def as_system_prompt(self) -> str:
        data = self._load()
        if not data:
            return ""
        return "Known facts about the user:\n" + "\n".join(
            f"- {k}: {v}" for k, v in sorted(data.items()))


def _is_tool_result(block) -> bool:
    return isinstance(block, dict) and block.get("type") == "tool_result"


def trim_old_tool_results(messages: list, keep_last: int = 2) -> list:
    out = copy.deepcopy(messages)
    results = [b for msg in out if isinstance(msg.get("content"), list)
               for b in msg["content"] if _is_tool_result(b)]
    stale = results[:-keep_last] if keep_last else results
    for b in stale:
        b["content"] = CLEARED
    return out


def estimate_tokens(messages: list) -> int:
    return len(json.dumps(messages, default=str)) // 4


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
