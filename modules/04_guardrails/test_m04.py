import os

import pytest

from agentlab.testing import load

m = load(__file__)


@pytest.fixture
def box(tmp_path):
    (tmp_path / "ws").mkdir()
    (tmp_path / "secret.txt").write_text("top secret")
    return m.Sandbox(tmp_path / "ws"), tmp_path


@pytest.mark.parametrize("evil", ["../secret.txt", "a/../../secret.txt", "/etc/passwd"])
def test_traversal_blocked(box, evil):
    sb, _ = box
    with pytest.raises(PermissionError):
        sb.resolve(evil)


def test_symlink_escape_blocked(box):
    sb, tmp = box
    os.symlink(tmp / "secret.txt", sb.root / "link.txt")
    with pytest.raises(PermissionError):
        sb.run_tool("read_file", {"path": "link.txt"})


def test_file_tools(box):
    sb, _ = box
    assert "wrote 5 chars" in sb.run_tool("write_file", {"path": "d/a.txt", "content": "hello"})
    assert sb.run_tool("read_file", {"path": "d/a.txt"}) == "hello"
    sb.run_tool("write_file", {"path": "b.txt", "content": "x"})
    assert sb.run_tool("list_dir", {"path": "."}) == "b.txt\nd"


def test_policy():
    asked = []
    inner = lambda n, i: f"ran {n}"  # noqa: E731
    g = m.guard(inner, {"read": "allow", "write": "ask", "rm": "deny"},
                approve=lambda n, i: asked.append(n) or i.get("ok", False))
    assert g("read", {}) == "ran read"
    assert g("write", {"ok": True}) == "ran write"
    with pytest.raises(PermissionError, match="declined"):
        g("write", {"ok": False})
    with pytest.raises(PermissionError, match="policy"):
        g("rm", {})
    with pytest.raises(PermissionError, match="policy"):
        g("unlisted_tool", {})  # default deny
    assert asked == ["write", "write"]


def test_redaction_applied_by_guard():
    g = m.guard(lambda n, i: "key=sk-ant-api03-abcdefghijk and AKIAABCDEFGHIJKLMNOP",
                {"read": "allow"}, approve=lambda n, i: True)
    out = g("read", {})
    assert "sk-ant" not in out and "AKIA" not in out and out.count("[REDACTED]") == 2
