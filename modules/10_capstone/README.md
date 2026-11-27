# Module 10 — Capstone: ship a real agent

No starter code this time. Pick a project, build it with what you learned, and
prove it works with an eval. This is where "I did the exercises" becomes "I can
build agents."

## Pick one
1. **Repo onboarding agent** — given a repo path, answers "how does X work?" with
   file:line citations. Tools: list/read/grep (sandboxed). A sub-agent per question.
   A skill for "how to write a good architecture summary".
2. **Personal research assistant** — takes a question, plans sub-questions, fans out
   workers (web search via the API's server-side `web_search` tool), merges into a
   cited brief. Long-term memory of your interests.
3. **Inbox/ticket triage agent** — reads a folder of `.txt` tickets, classifies, drafts
   replies, and asks for approval before "sending" (writing to `outbox/`).
   Prompt-injection tickets included in your test data.
4. **Your own idea** — something from your job. Best option if you have one.

## Requirements (the rubric)
| # | Requirement | Module |
|---|---|---|
| 1 | Bounded agent loop handling every stop reason (yours or the SDK's) | 03 / 09 |
| 2 | ≥3 well-described tools, inputs validated, errors returned as results | 02 |
| 3 | Least-privilege permissions + human approval for side effects | 04 |
| 4 | Context strategy: trimming, memory, or sub-agents — justify the choice | 05 / 07 |
| 5 | At least one skill (`SKILL.md`) the agent loads on demand | 06 |
| 6 | An eval: ≥10 cases, ≥1 trajectory grader, ≥1 LLM-judge, 3 trials | 08 |
| 7 | A trace/log of a full run, and cost per task | 03 / 08 |
| 8 | `DESIGN.md`: why an agent (not a workflow)? what failed in evals and how you fixed it | all |

## Suggested process
1. Write 10 eval cases **first** (what does success look like?).
2. Build the simplest version — single agent, few tools. Run evals. Record score.
3. Improve one thing at a time; re-run evals after each change (hill-climb).
4. Only add sub-agents / memory when an eval failure shows you need them.

Put your project in `modules/10_capstone/<project-name>/`. Ask the
`agentlab-coach` skill in Claude Code to review it against this rubric.

## Where next
- **Managed Agents** — Anthropic-hosted agents: persisted configs, per-session
  sandboxes, scheduled deployments, multi-agent workflows. Port your capstone to it and
  compare what you no longer have to build.
- **MCP** — expose your capstone's tools as an MCP server so Claude Code, the Agent
  SDK and other clients can all use them.
- Read Anthropic's engineering posts: *Building effective agents*, *Writing tools for
  agents*, *Effective context engineering for AI agents*, *Equipping agents for the
  real world with Agent Skills*.
