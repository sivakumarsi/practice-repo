import pytest

from agentlab.llm import FakeLLM, response, text, tool_use
from agentlab.testing import load

m = load(__file__)
TOOLS = [{"name": "add", "description": "add numbers", "input_schema": {"type": "object"}}]


def add_tool(name, input):
    if name != "add":
        raise ValueError("unknown tool")
    return str(input["a"] + input["b"])


def test_direct_answer():
    llm = FakeLLM([response(text("42"))])
    r = m.run_agent(llm, "q", TOOLS, add_tool)
    assert (r.text, r.stop, r.turns) == ("42", "end_turn", 1)


def test_multi_step_tool_use():
    llm = FakeLLM([
        response(tool_use("add", {"a": 1, "b": 2}, id="t1")),
        response(tool_use("add", {"a": 3, "b": 4}, id="t2")),
        response(text("done: 3 and 7")),
    ])
    r = m.run_agent(llm, "q", TOOLS, add_tool)
    assert r.stop == "end_turn" and r.turns == 3
    # The 2nd call must include the 1st tool result
    sent = llm.calls[1]["messages"]
    assert sent[-1]["role"] == "user"
    assert sent[-1]["content"][0] == {"type": "tool_result", "tool_use_id": "t1", "content": "3"}
    assert llm.calls[0]["tools"] == TOOLS


def test_parallel_calls_go_in_one_message_and_errors_are_results():
    llm = FakeLLM([
        response(tool_use("add", {"a": 1, "b": 1}, id="x"), tool_use("bogus", {}, id="y")),
        response(text("ok")),
    ])
    r = m.run_agent(llm, "q", TOOLS, add_tool)
    last_user = llm.calls[1]["messages"][-1]
    assert len(last_user["content"]) == 2
    assert last_user["content"][1]["is_error"] is True
    assert r.text == "ok"


@pytest.mark.parametrize("reason", ["max_tokens", "refusal"])
def test_bad_stops_do_not_run_tools(reason):
    called = []
    llm = FakeLLM([response(tool_use("add", {"a": 1, "b": 1}), stop_reason=reason)])
    r = m.run_agent(llm, "q", TOOLS, lambda n, i: called.append(n) or "x")
    assert r.stop == reason and called == []


def test_pause_turn_continues():
    llm = FakeLLM([response(text("searching..."), stop_reason="pause_turn"), response(text("found"))])
    r = m.run_agent(llm, "q", TOOLS, add_tool)
    assert r.text == "found" and r.turns == 2


def test_turn_limit():
    llm = FakeLLM([response(tool_use("add", {"a": 0, "b": 0})) for _ in range(3)])
    r = m.run_agent(llm, "q", TOOLS, add_tool, max_turns=3)
    assert r.stop == "max_turns" and r.turns == 3


def test_trace_called():
    lines = []
    llm = FakeLLM([response(tool_use("add", {"a": 1, "b": 2})), response(text("3"))])
    m.run_agent(llm, "q", TOOLS, add_tool, trace=lines.append)
    assert any("add" in line for line in lines)
