from pathlib import Path

import pytest

from agentlab.llm import FakeLLM, response, text, tool_use
from agentlab.loop import run_agent
from agentlab.testing import load

m = load(__file__)
SKILLS = Path(__file__).parent / "skills"


def write(tmp_path, folder, content):
    d = tmp_path / folder
    d.mkdir()
    (d / "SKILL.md").write_text(content)
    return d / "SKILL.md"


def test_parse_valid(tmp_path):
    p = write(tmp_path, "demo", "---\nname: demo-skill\ndescription: Does demos. Use for demos.\n---\n# Body\nStep 1\n")
    s = m.parse_skill(p)
    assert (s.name, s.description, s.body) == ("demo-skill", "Does demos. Use for demos.", "# Body\nStep 1")
    assert s.folder == p.parent


@pytest.mark.parametrize("bad", [
    "no frontmatter here",
    "---\nname: Bad Name\ndescription: x\n---\nbody",
    "---\nname: ok\n---\nbody",
    "---\nname: " + "a" * 65 + "\ndescription: x\n---\nbody",
])
def test_parse_invalid(tmp_path, bad):
    with pytest.raises(ValueError):
        m.parse_skill(write(tmp_path, "bad", bad))


def test_every_skill_in_repo_is_valid():
    skills = m.discover(SKILLS)
    assert len(skills) >= 2
    for s in skills:
        assert s.folder.name == s.name, "folder name should match skill name"
        assert "use" in s.description.lower(), f"{s.name}: say WHEN to use it in the description"


def test_index_is_level1_only():
    idx = m.skills_index(m.discover(SKILLS))
    assert "- commit-message: " in idx and "load_skill" in idx
    assert "Subject line" not in idx, "bodies must not leak into the index"


def test_library_levels_2_and_3():
    lib = m.SkillLibrary(SKILLS)
    assert "Subject line" in lib.run_tool("load_skill", {"name": "commit-message"})
    assert "Revert" in lib.run_tool("read_skill_file", {"name": "commit-message", "path": "reference/examples.md"})
    with pytest.raises(PermissionError):
        lib.run_tool("read_skill_file", {"name": "commit-message", "path": "../csv-insights/SKILL.md"})
    with pytest.raises(ValueError):
        lib.run_tool("load_skill", {"name": "nope"})
    assert lib.loaded == ["commit-message"]


def test_agent_loads_skill_on_demand():
    lib = m.SkillLibrary(SKILLS)
    llm = FakeLLM([response(tool_use("load_skill", {"name": "csv-insights"})),
                   response(text("report"))])
    run_agent(llm, "analyse a,b\n1,2", m.SkillLibrary.TOOLS, lib.run_tool,
              system=m.skills_index(list(lib.skills.values())))
    assert lib.loaded == ["csv-insights"]
    assert "Report template" in llm.calls[1]["messages"][-1]["content"][0]["content"]
