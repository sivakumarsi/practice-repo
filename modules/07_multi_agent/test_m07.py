import threading
import time

from agentlab.llm import FakeLLM, response, text, tool_use
from agentlab.loop import run_agent
from agentlab.testing import load

m = load(__file__)


class Factory:
    """Hands out one scripted FakeLLM per worker and remembers them."""

    def __init__(self, scripts):
        self.scripts = list(scripts)
        self.made = []
        self.lock = threading.Lock()

    def __call__(self):
        with self.lock:
            llm = FakeLLM(self.scripts.pop(0))
            self.made.append(llm)
            return llm


def test_worker_gets_fresh_context_and_own_tools():
    factory = Factory([[response(text("Lisbon: mild, cheap-ish"))]])
    worker_tools = [{"name": "search", "description": "s", "input_schema": {"type": "object"}}]
    delegate = m.make_delegate_tool(factory, worker_tools, lambda n, i: "")

    lead = FakeLLM([response(tool_use("delegate", {"task": "Describe Lisbon"})),
                    response(text("summary"))])
    r = run_agent(lead, "SECRET orchestrator context", [m.DELEGATE_TOOL], delegate)

    worker_call = factory.made[0].calls[0]
    assert worker_call["messages"] == [{"role": "user", "content": "Describe Lisbon"}]
    assert "SECRET" not in str(worker_call), "worker must not see orchestrator history"
    assert worker_call["tools"] == worker_tools
    assert worker_call["system"] == m.WORKER_SYSTEM
    assert lead.calls[1]["messages"][-1]["content"][0]["content"] == "Lisbon: mild, cheap-ish"
    assert r.text == "summary"


def test_each_delegation_gets_new_llm():
    factory = Factory([[response(text("a"))], [response(text("b"))]])
    d = m.make_delegate_tool(factory, [], lambda n, i: "")
    assert d("delegate", {"task": "1"}) == "a"
    assert d("delegate", {"task": "2"}) == "b"
    assert len(factory.made) == 2


def test_truncation_and_failure():
    factory = Factory([[response(text("x" * 50))],
                       [response(text("cut"), stop_reason="max_tokens")]])
    d = m.make_delegate_tool(factory, [], lambda n, i: "", max_chars=10)
    assert d("delegate", {"task": "t"}) == "x" * 10 + "…[truncated]"
    try:
        d("delegate", {"task": "t"})
        raise AssertionError("expected RuntimeError")
    except RuntimeError as e:
        assert "max_tokens" in str(e)


def test_fan_out_parallel_ordered_and_isolated_failures():
    def slow_delegate(name, input):
        t = input["task"]
        time.sleep(0.2)
        if t == "boom":
            raise RuntimeError("worker crashed")
        return t.upper()

    start = time.time()
    out = m.fan_out(slow_delegate, ["a", "boom", "c", "d"], max_workers=4)
    assert out == ["A", "Error: worker crashed", "C", "D"]
    assert time.time() - start < 0.6, "should run in parallel"
