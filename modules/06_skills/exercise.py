"""Module 06 exercise: a progressive-disclosure skill loader."""
import re
from dataclasses import dataclass
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


@dataclass
class Skill:
    name: str
    description: str
    body: str      # markdown after the frontmatter
    folder: Path


def parse_skill(path: str | Path) -> Skill:
    """TODO: parse a SKILL.md.

    Format: a first line '---', then `key: value` lines, then '---', then the body.
    (Real skills use YAML; simple `key: value` per line is enough here.)
    Validate, raising ValueError on failure:
      - frontmatter present with name and description
      - name matches NAME_RE and is <= 64 chars
      - description is non-empty and <= 1024 chars
    Return Skill(name, description, body.strip(), folder=path.parent).
    """
    raise NotImplementedError("TODO")


def discover(root: str | Path) -> list[Skill]:
    """TODO: parse every <root>/*/SKILL.md, sorted by name."""
    raise NotImplementedError("TODO")


def skills_index(skills: list[Skill]) -> str:
    """TODO (level 1): a system-prompt block like

    You have these skills. When a task matches a skill's description, call
    load_skill with its name BEFORE doing the task.
    - commit-message: Write a git commit ...
    - csv-insights: Analyse CSV ...
    """
    raise NotImplementedError("TODO")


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
        self.loaded: list[str] = []  # names loaded, in order (useful for evals!)

    def run_tool(self, name: str, input: dict) -> str:
        """TODO:
        load_skill      -> record in self.loaded, return the body (level 2)
        read_skill_file -> return the file's text; raise PermissionError if the path
                           escapes the skill folder (level 3)
        unknown skill   -> ValueError listing available names
        """
        raise NotImplementedError("TODO")


if __name__ == "__main__":
    import sys
    from agentlab.llm import RealLLM
    from agentlab.loop import run_agent

    lib = SkillLibrary(Path(__file__).parent / "skills")
    system = "You are a helpful assistant.\n\n" + skills_index(list(lib.skills.values()))
    r = run_agent(RealLLM(), " ".join(sys.argv[1:]) or "Write a commit message for: add dark mode",
                  SkillLibrary.TOOLS, lib.run_tool, system=system, trace=print)
    print(f"\nskills loaded: {lib.loaded}\n\n{r.text}")
