"""Module 06 reference solution."""
import re
from dataclasses import dataclass
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


@dataclass
class Skill:
    name: str
    description: str
    body: str
    folder: Path


def parse_skill(path: str | Path) -> Skill:
    path = Path(path)
    text = path.read_text()
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if not m:
        raise ValueError(f"{path}: missing --- frontmatter ---")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    name, desc = meta.get("name", ""), meta.get("description", "")
    if not NAME_RE.match(name) or len(name) > 64:
        raise ValueError(f"{path}: invalid name {name!r} (lowercase-hyphenated, <=64)")
    if not desc or len(desc) > 1024:
        raise ValueError(f"{path}: description must be 1..1024 chars")
    return Skill(name, desc, m.group(2).strip(), path.parent)


def discover(root: str | Path) -> list[Skill]:
    return sorted((parse_skill(p) for p in Path(root).glob("*/SKILL.md")),
                  key=lambda s: s.name)


def skills_index(skills: list[Skill]) -> str:
    lines = ["You have these skills. When a task matches a skill's description, call "
             "load_skill with its name BEFORE doing the task."]
    lines += [f"- {s.name}: {s.description}" for s in skills]
    return "\n".join(lines)


class SkillLibrary:
    TOOLS = [
        {"name": "load_skill",
         "description": "Load the full instructions of a skill by name.",
         "input_schema": {"type": "object", "properties": {"name": {"type": "string"}},
                          "required": ["name"]}},
        {"name": "read_skill_file",
         "description": "Read a supporting file referenced by a loaded skill.",
         "input_schema": {"type": "object",
                          "properties": {"name": {"type": "string"}, "path": {"type": "string"}},
                          "required": ["name", "path"]}},
    ]

    def __init__(self, root: str | Path):
        self.skills = {s.name: s for s in discover(root)}
        self.loaded: list[str] = []

    def _get(self, name: str) -> Skill:
        if name not in self.skills:
            raise ValueError(f"unknown skill {name!r}; available: {sorted(self.skills)}")
        return self.skills[name]

    def run_tool(self, name: str, input: dict) -> str:
        if name == "load_skill":
            skill = self._get(input["name"])
            self.loaded.append(skill.name)
            return skill.body
        if name == "read_skill_file":
            skill = self._get(input["name"])
            root = skill.folder.resolve()
            p = (root / input["path"]).resolve()
            if not p.is_relative_to(root):
                raise PermissionError("path escapes skill folder")
            return p.read_text()
        raise ValueError(f"unknown tool: {name}")


if __name__ == "__main__":
    import sys
    from agentlab.llm import RealLLM
    from agentlab.loop import run_agent

    lib = SkillLibrary(Path(__file__).parent / "skills")
    system = "You are a helpful assistant.\n\n" + skills_index(list(lib.skills.values()))
    r = run_agent(RealLLM(), " ".join(sys.argv[1:]) or "Write a commit message for: add dark mode",
                  SkillLibrary.TOOLS, lib.run_tool, system=system, trace=print)
    print(f"\nskills loaded: {lib.loaded}\n\n{r.text}")
