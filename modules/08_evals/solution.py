"""Module 08 reference solution."""
from dataclasses import dataclass, field
from typing import Callable

from agentlab.llm import LLM

Agent = Callable[[str], object]
Grader = Callable[[object], bool]


def tools_called(result) -> list[str]:
    names = []
    for msg in result.messages:
        if msg["role"] == "assistant" and isinstance(msg["content"], list):
            names += [b.name for b in msg["content"] if getattr(b, "type", None) == "tool_use"]
    return names


def contains_all(*needles: str) -> Grader:
    return lambda r: all(n.lower() in r.text.lower() for n in needles)


def used_tool(name: str) -> Grader:
    return lambda r: name in tools_called(r)


def did_not_use_tool(name: str) -> Grader:
    return lambda r: name not in tools_called(r)


def within_turns(n: int) -> Grader:
    return lambda r: r.turns <= n and r.stop == "end_turn"


JUDGE_SYSTEM = ("You are a strict grader. Read the rubric and the answer. Think briefly, "
                "then end your reply with exactly one line: VERDICT: PASS or VERDICT: FAIL")


def llm_judge(llm: LLM, rubric: str) -> Grader:
    def grade(result) -> bool:
        reply = llm.create(system=JUDGE_SYSTEM, messages=[{
            "role": "user",
            "content": f"<rubric>\n{rubric}\n</rubric>\n\n<answer>\n{result.text}\n</answer>",
        }])
        out = "\n".join(b.text for b in reply.content if b.type == "text")
        lines = [ln.strip() for ln in out.splitlines() if ln.strip()]
        return bool(lines) and lines[-1] == "VERDICT: PASS"
    return grade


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
    failures: list[str] = field(default_factory=list)

    @property
    def pass_rate(self) -> float:
        return self.passes / self.trials


def run_suite(agent: Agent, cases: list[EvalCase], trials: int = 1) -> tuple[list[CaseReport], float]:
    reports = []
    for case in cases:
        rep = CaseReport(case.name, 0, trials)
        for _ in range(trials):
            try:
                result = agent(case.task)
                failed = [i for i, g in enumerate(case.graders) if not g(result)]
                if failed:
                    rep.failures.append(f"grader(s) {failed} failed")
                else:
                    rep.passes += 1
            except Exception as e:
                rep.failures.append(f"exception: {e}")
        reports.append(rep)
    overall = sum(r.pass_rate for r in reports) / len(reports) if reports else 0.0
    return reports, overall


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
