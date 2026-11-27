from agentlab.llm import response, text, tool_use
from agentlab.testing import load

m = load(__file__)


def test_schemas_are_well_formed():
    names = {t["name"] for t in m.TOOLS}
    assert names == {"calculator", "word_count"}
    for t in m.TOOLS:
        assert len(t["description"]) > 20, "write a real description - it's a prompt!"
        s = t["input_schema"]
        assert s["type"] == "object"
        assert s.get("additionalProperties") is False
        assert set(s["required"]) == set(s["properties"])


def test_run_tool():
    assert m.run_tool("calculator", {"expression": "(3+4)*2"}) == "14"
    assert m.run_tool("word_count", {"text": "the quick brown fox"}) == "4"


def test_parallel_results_and_errors():
    r = response(
        text("Let me compute both."),
        tool_use("calculator", {"expression": "2**10"}, id="a"),
        tool_use("calculator", {"expression": "__import__('os')"}, id="b"),
        tool_use("nope", {}, id="c"),
    )
    results = m.tool_results_for(r)
    assert [x["tool_use_id"] for x in results] == ["a", "b", "c"]
    assert results[0]["content"] == "1024" and not results[0].get("is_error")
    assert results[1]["is_error"] is True and results[1]["content"].startswith("Error")
    assert results[2]["is_error"] is True
