from agentlab.testing import load

m = load(__file__)


def test_memory_persists_across_instances(tmp_path):
    p = tmp_path / "mem.json"
    a = m.MemoryStore(p)
    assert a.run_tool("remember", {"key": "name", "value": "Sam"}) == "saved name"
    a.run_tool("remember", {"key": "units", "value": "Metric"})
    b = m.MemoryStore(p)  # new "session"
    assert b.run_tool("recall", {"query": "metric"}) == "units: Metric"
    assert b.run_tool("recall", {"query": ""}) == "name: Sam\nunits: Metric"
    assert "name: Sam" in b.as_system_prompt()
    assert b.run_tool("forget", {"key": "name"}) == "forgot name"
    assert b.run_tool("forget", {"key": "name"}) == "no such key"
    assert m.MemoryStore(tmp_path / "empty.json").as_system_prompt() == ""
    assert m.MemoryStore(tmp_path / "empty.json").run_tool("recall", {"query": "x"}) == "no memories"


def _transcript():
    msgs = [{"role": "user", "content": "task"}]
    for i in range(4):
        msgs.append({"role": "assistant", "content": [
            {"type": "tool_use", "id": f"t{i}", "name": "read", "input": {}}]})
        msgs.append({"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": f"t{i}", "content": "x" * 1000}]})
    return msgs


def test_trim_keeps_newest_and_pairs():
    msgs = _transcript()
    out = m.trim_old_tool_results(msgs, keep_last=2)
    results = [b for msg in out if isinstance(msg["content"], list)
               for b in msg["content"] if b["type"] == "tool_result"]
    assert [r["tool_use_id"] for r in results] == ["t0", "t1", "t2", "t3"]
    assert [r["content"] == m.CLEARED for r in results] == [True, True, False, False]
    assert msgs[2]["content"][0]["content"] == "x" * 1000, "must not mutate input"


def test_estimate_tokens_shrinks_after_trim():
    msgs = _transcript()
    before = m.estimate_tokens(msgs)
    after = m.estimate_tokens(m.trim_old_tool_results(msgs, keep_last=1))
    assert before > 1000 and after < before / 2
