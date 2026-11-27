from itertools import cycle

from agentlab.llm import FakeLLM, response, text, tool_use
from agentlab.loop import AgentResult
from agentlab.testing import load

m = load(__file__)


def result(txt="", tools=(), turns=1, stop="end_turn"):
    msgs = [{"role": "user", "content": "t"}]
    if tools:
        msgs.append({"role": "assistant", "content": [tool_use(t, {}) for t in tools]})
    return AgentResult(txt, stop, turns, msgs)


def test_graders():
    r = result("The Answer is 42", tools=["calculator"], turns=2)
    assert m.contains_all("answer", "42")(r)
    assert not m.contains_all("43")(r)
    assert m.used_tool("calculator")(r) and not m.used_tool("search")(r)
    assert m.did_not_use_tool("rm")(r) and not m.did_not_use_tool("calculator")(r)
    assert m.within_turns(2)(r) and not m.within_turns(1)(r)
    assert not m.within_turns(5)(result(stop="max_turns"))


def test_llm_judge_parses_verdict():
    llm = FakeLLM([response(text("Looks right.\nVERDICT: PASS")),
                   response(text("VERDICT: PASS\nactually no\nVERDICT: FAIL")),
                   response(text("I think it passes"))])
    g = m.llm_judge(llm, "must be correct")
    assert g(result("ans")) is True
    assert g(result("ans")) is False
    assert g(result("ans")) is False, "malformed verdict must fail"
    sent = llm.calls[0]
    assert sent["system"] == m.JUDGE_SYSTEM
    assert "must be correct" in sent["messages"][0]["content"]
    assert "ans" in sent["messages"][0]["content"]


def test_run_suite_trials_flakiness_and_exceptions():
    flaky = cycle(["good", "bad"])

    def agent(task):
        if task == "crash":
            raise RuntimeError("kaboom")
        if task == "flaky":
            return result(next(flaky))
        return result("good")

    cases = [m.EvalCase("solid", "x", [m.contains_all("good")]),
             m.EvalCase("flaky", "flaky", [m.contains_all("good")]),
             m.EvalCase("crash", "crash", [m.contains_all("good")])]
    reports, overall = m.run_suite(agent, cases, trials=4)
    rates = {r.name: r.pass_rate for r in reports}
    assert rates == {"solid": 1.0, "flaky": 0.5, "crash": 0.0}
    assert abs(overall - 0.5) < 1e-9
    crash = next(r for r in reports if r.name == "crash")
    assert len(crash.failures) == 4 and "kaboom" in crash.failures[0]
