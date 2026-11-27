# Module 06 — Skills: packaged expertise with progressive disclosure

**Goal:** understand Agent Skills by building a skill loader, then author skills for
Claude Code itself.

## Concepts
A **skill** is a folder with a `SKILL.md`:
```markdown
---
name: csv-insights
description: Analyse CSV files and produce a short insight report. Use when the user
  provides a .csv or asks for stats/trends from tabular data.
---
# CSV insights
1. Load the file ... (detailed instructions)
See reference/checklist.md for the full checklist.
```
plus optional extra files (scripts, references, templates).

**Why skills instead of one giant system prompt? Progressive disclosure:**

| Level | What the model sees | When |
|---|---|---|
| 1. Index | `name` + `description` only (~50 tokens/skill) | Always, in the system prompt |
| 2. Body | Full `SKILL.md` instructions | When the model decides the skill is relevant |
| 3. Resources | Extra files / scripts in the folder | Only if the body points to them |

You can install 100 skills and pay ~5k tokens, not 500k. The **description is the
trigger** — write it as "what it does + *when to use it*".

**Tools vs skills vs MCP vs sub-agents**
- **Tool**: a function the model can *call* (does something).
- **Skill**: *knowledge/procedure* the model can *load* (knows how to do something;
  often tells it how to use tools/scripts).
- **MCP server**: a standard way to *ship tools* from another process/service.
- **Sub-agent**: a *separate context* doing delegated work (Module 07).

Where skills live in the real world:
- **Claude Code:** `.claude/skills/<name>/SKILL.md` (project) or `~/.claude/skills/` (personal).
- **Claude Agent SDK:** loaded from the same folders (`setting_sources=["project"]`).
- **Claude API:** uploaded via the Skills API and run in the code-execution container.
- **Managed Agents:** attached to an agent config.

## Exercise part A — build a skill loader (`exercise.py`)
1. `parse_skill(path)` — parse frontmatter + body, validate name/description.
2. `discover(root)` — find all `*/SKILL.md`.
3. `skills_index(skills)` — the level-1 system-prompt block.
4. `SkillLibrary.run_tool` — `load_skill` (level 2) and `read_skill_file` (level 3,
   sandboxed to the skill's folder — reuse your Module 04 instincts).

```bash
pytest modules/06_skills
```
Live: `python modules/06_skills/exercise.py "Write a commit message for: fixed login bug where tokens expired early"`
Watch the trace: Claude sees only the index, then *chooses* to `load_skill`.

## Exercise part B — write your own skill
1. Create `skills/<your-skill>/SKILL.md` (ideas: `code-review-checklist`,
   `meeting-notes`, `sql-style`). The tests validate every skill in `skills/`.
2. Run the live demo with a prompt that *should* trigger it, and one that shouldn't.
   If it misfires, fix the **description**, not the body.

## Exercise part C — a skill for Claude Code
This repo ships `.claude/skills/agentlab-coach/`. Open Claude Code in this repo and ask
"coach me on module 03" — it triggers by description. Then write your own Claude Code
skill in `.claude/skills/`, e.g. one that runs a module's tests and explains failures
without revealing the solution.
