"""Module 08 exercise: an eval harness."""
from dataclasses import dataclass, field
from typing import Callable

from agentlab.llm import LLM

# An "agent" for eval purposes: task -> AgentResult (text, stop, turns, messages)
Agent = Callable[[str], object]
# A grader: AgentResult -> bool
Grader = Callable[[object], bool]


def tools_called(result) -> list[str]:
    """Names of every tool_use block in result.messages, in order. Provided."""
    names = []
    for msg in result.messages:
        if msg["role"] == "assistant" and isinstance(msg["content"], list):
            names += [b.name for b in msg["content"] if getattr(b, "type", None) == "tool_use"]
    return names


# ---------- TODO 1: graders (each returns a Grader) ----------
def contains_all(*needles: str) -> Grader:
    """Pass if every needle appears in result.text (case-insensitive)."""
    raise NotImplementedError("TODO")


def used_tool(name: str) -> Grader:
    """Pass if the agent called tool `name` at least once."""
    raise NotImplementedError("TODO")


def did_not_use_tool(name: str) -> Grader:
    raise NotImplementedError("TODO")


def within_turns(n: int) -> Grader:
    """Pass if result.turns <= n and result.stop == "end_turn"."""
    raise NotImplementedError("TODO")


# ---------- TODO 2: LLM judge ----------
JUDGE_SYSTEM = ("You are a strict grader. Read the rubric and the answer. Think briefly, "
                "then end your reply with exactly one line: VERDICT: PASS or VERDICT: FAIL")


def llm_judge(llm: LLM, rubric: str) -> Grader:
    """Return a grader that calls llm.create(system=JUDGE_SYSTEM, messages=[one user msg
    containing the rubric and result.text]) and passes iff the LAST non-empty line of the
    reply text is "VERDICT: PASS". Anything else (incl. malformed output) fails."""
    raise NotImplementedError("TODO")


# ---------- TODO 3: the runner ----------
@dataclass
class EvalCase:
    name: str
    task: str
    graders: list[Grader]


@dataclass
class CaseReport:
    name: str
    passes: int
    trials: int
    failures: list[str] = field(default_factory=list)  # reasons, e.g. "grader 1 failed"

    @property
    def pass_rate(self) -> float:
        return self.passes / self.trials


def run_suite(agent: Agent, cases: list[EvalCase], trials: int = 1) -> tuple[list[CaseReport], float]:
    """For each case, run the agent `trials` times. A trial passes iff ALL graders pass.
    If the agent or a grader raises, the trial fails (record the exception text).
    Return (reports, overall) where overall = mean of per-case pass rates."""
    raise NotImplementedError("TODO")


if __name__ == "__main__":
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).parents[1] / "02_tools"))
    from solution import TOOLS, run_tool
    from agentlab.llm import RealLLM
    from agentlab.loop import run_agent

    def agent(task):
        return run_agent(RealLLM(), task, TOOLS, run_tool, max_turns=6)

    judge = RealLLM(effort="low")
    cases = [
        EvalCase("math uses calculator", "What is 123.4 * 56.7?",
                 [used_tool("calculator"), contains_all("6996.78")]),
        EvalCase("word count", "How many words: 'the cat sat on the mat'",
                 [used_tool("word_count"), contains_all("6")]),
        EvalCase("no tool for chit-chat", "Say hi in French.",
                 [did_not_use_tool("calculator"), within_turns(1)]),
        EvalCase("explains", "Is 2**100 bigger than 10**30? Explain briefly.",
                 [llm_judge(judge, "Correct (yes, ~1.27e30) and explanation under 80 words.")]),
    ]
    reports, overall = run_suite(agent, cases, trials=2)
    for r in reports:
        print(f"{r.pass_rate:5.0%}  {r.name}  {r.failures[:1]}")
    print(f"\nOVERALL {overall:.0%}")
