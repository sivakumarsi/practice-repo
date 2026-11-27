"""Module 07 reference solution."""
from concurrent.futures import ThreadPoolExecutor
from typing import Callable

from agentlab.llm import LLM
from agentlab.loop import run_agent

DELEGATE_TOOL = {
    "name": "delegate",
    "description": ("Hand a self-contained sub-task to a worker agent with its own fresh "
                    "context. The worker cannot see this conversation, so include all "
                    "needed details in `task`. Returns the worker's final answer. Call "
                    "several times in parallel for independent sub-tasks."),
    "input_schema": {"type": "object",
                     "properties": {"task": {"type": "string"}},
                     "required": ["task"]},
}

WORKER_SYSTEM = ("You are a focused worker agent. Complete only the task given. "
                 "Reply with a compact answer (under 150 words), no preamble.")


def make_delegate_tool(
    llm_factory: Callable[[], LLM],
    worker_tools: list[dict],
    worker_run_tool: Callable[[str, dict], str],
    max_turns: int = 6,
    max_chars: int = 2000,
) -> Callable[[str, dict], str]:
    def run_tool(name: str, input: dict) -> str:
        if name != "delegate":
            raise ValueError(f"unknown tool: {name}")
        result = run_agent(llm_factory(), input["task"], worker_tools, worker_run_tool,
                           system=WORKER_SYSTEM, max_turns=max_turns)
        if result.stop != "end_turn":
            raise RuntimeError(f"worker stopped: {result.stop}")
        out = result.text
        return out if len(out) <= max_chars else out[:max_chars] + "…[truncated]"
    return run_tool


def fan_out(delegate: Callable[[str, dict], str], tasks: list[str],
            max_workers: int = 4) -> list[str]:
    def one(task: str) -> str:
        try:
            return delegate("delegate", {"task": task})
        except Exception as e:
            return f"Error: {e}"
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        return list(pool.map(one, tasks))  # map preserves order


if __name__ == "__main__":
    from agentlab.llm import RealLLM

    delegate = make_delegate_tool(lambda: RealLLM(effort="low"), [], lambda n, i: "")
    lead = RealLLM()
    r = run_agent(lead, "Compare Lisbon, Seoul and Toronto as places for a remote software "
                  "engineer to live for a year: cost, time zone overlap with London, climate. "
                  "Delegate one city per worker, then write a comparison table.",
                  [DELEGATE_TOOL], delegate, trace=print, max_turns=8)
    print(r.text)
