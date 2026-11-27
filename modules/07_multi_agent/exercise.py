"""Module 07 exercise: orchestrator-workers."""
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
    """TODO: return run_tool(name, input) handling name == "delegate":
      - create a NEW llm via llm_factory() for each delegation
      - run_agent(llm, input["task"], worker_tools, worker_run_tool,
                  system=WORKER_SYSTEM, max_turns=max_turns)
      - if result.stop != "end_turn": raise RuntimeError(f"worker stopped: {stop}")
        (the loop turns this into an is_error tool_result for the orchestrator)
      - return result.text truncated to max_chars (append "…[truncated]" if cut)
    Any other tool name -> ValueError.
    """
    raise NotImplementedError("TODO")


def fan_out(delegate: Callable[[str, dict], str], tasks: list[str],
            max_workers: int = 4) -> list[str]:
    """TODO: run delegate("delegate", {"task": t}) for every task concurrently with a
    ThreadPoolExecutor; return results in the SAME ORDER as tasks. If one fails, its
    slot should be "Error: <message>" - the others must still complete."""
    raise NotImplementedError("TODO")


if __name__ == "__main__":
    from agentlab.llm import RealLLM

    delegate = make_delegate_tool(lambda: RealLLM(effort="low"), [], lambda n, i: "")
    lead = RealLLM()
    r = run_agent(lead, "Compare Lisbon, Seoul and Toronto as places for a remote software "
                  "engineer to live for a year: cost, time zone overlap with London, climate. "
                  "Delegate one city per worker, then write a comparison table.",
                  [DELEGATE_TOOL], delegate, trace=print, max_turns=8)
    print(r.text)
