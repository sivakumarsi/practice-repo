"""Tests run in file order. Use `-x` to stop at the first failure."""
from agentlab.llm import Block
from agentlab.testing import load

m = load(__file__)


def test_1_add():
    assert m.add(2, 3) == 5
    assert m.add(-1, 1) == 0


def test_2_greet():
    assert m.greet("Sam") == "Hello, Sam!"


def test_2_join_lines():
    assert m.join_lines(["a", "b", "c"]) == "a\nb\nc"


def test_3_total():
    assert m.total([1, 2, 3]) == 6
    assert m.total([]) == 0


def test_4_size_label():
    assert m.size_label(500) == "big"
    assert m.size_label(0) == "zero"
    assert m.size_label(7) == "small"


def test_5_make_message():
    assert m.make_message("user", "Hi") == {"role": "user", "content": "Hi"}


def test_5_roles():
    msgs = [{"role": "user", "content": "a"}, {"role": "assistant", "content": "b"}]
    assert m.roles(msgs) == ["user", "assistant"]


def test_6_only_text():
    blocks = [Block(type="thinking", text=""), Block(type="text", text="Hello"),
              Block(type="tool_use", name="calc"), Block(type="text", text="world")]
    assert m.only_text(blocks) == ["Hello", "world"]


def test_8_notebook():
    nb = m.Notebook()
    assert nb.notes == []
    assert nb.write("hi") == 1
    assert nb.write("there") == 2
    assert nb.notes == ["hi", "there"]
    assert m.Notebook().notes == [], "each Notebook needs its own list"


def test_bonus_safe_divide():
    assert m.safe_divide(6, 3) == 2
    assert m.safe_divide(1, 0) == "Error: division by zero"
