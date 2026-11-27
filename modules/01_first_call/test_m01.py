from agentlab.llm import FakeLLM, Block, response, text
from agentlab.testing import load

m = load(__file__)


def test_extract_text_skips_non_text_blocks():
    r = response(Block(type="thinking", text=""), text("Hello"), text("world"))
    assert m.extract_text(r) == "Hello\nworld"


def test_conversation_resends_full_history():
    llm = FakeLLM([response(text("Paris")), response(text("About 2.1 million"))])
    c = m.Conversation(llm, system="Be brief.")
    assert c.send("Capital of France?") == "Paris"
    assert c.send("Population?") == "About 2.1 million"

    second_call = llm.calls[1]
    roles = [msg["role"] for msg in second_call["messages"]]
    assert roles == ["user", "assistant", "user"], "history must be resent every call"
    assert second_call["system"] == "Be brief."


def test_assistant_turn_keeps_all_blocks():
    thinking = Block(type="thinking", text="")
    llm = FakeLLM([response(thinking, text("hi"))])
    c = m.Conversation(llm)
    c.send("hello")
    assert c.messages[-1]["content"][0] is thinking, "append response.content, not just text"
