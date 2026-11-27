---
name: commit-message
description: Write a git commit message in Conventional Commits style. Use whenever the user asks for a commit message, describes a code change to be committed, or pastes a diff.
---
# Commit message skill

Produce exactly one commit message:

1. Subject line: `<type>(<optional scope>): <imperative summary>`, max 72 chars.
   Types: feat, fix, docs, refactor, test, chore, perf.
2. Blank line, then a body (wrap at 72) explaining *why*, not *what*.
3. If the change breaks compatibility, add a footer `BREAKING CHANGE: ...`.

For tricky cases (reverts, multi-scope changes) read `reference/examples.md`.
Output only the message in a code block.
