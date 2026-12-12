---
name: project-continuity
description: Safely continue one Google Drive project across computers with an advisory session lock, Git synchronization, AGENTS.md, and HANDOFF.md. Use for project startup, shutdown, handoff, switching computers, resuming work, or checking whether another computer still owns the project.
---

# Project continuity

Use the bundled script for deterministic Git and lock handling. Keep user-facing output in Traditional Chinese.

## Commands

Run the script relative to this Skill directory:

- node scripts/continuity.mjs status --project PATH
- node scripts/continuity.mjs start --project PATH
- node scripts/continuity.mjs stop --project PATH --message "chore: 更新跨電腦交接"

Inspect its JSON output and explain blockers plainly.

## Start

1. Run start. The lock is advisory: a stable clean workspace may take over a lock from another computer while reporting the prior owner.
2. Never override a changing, dirty, corrupt, or diverged Git workspace.
3. Read AGENTS.md and HANDOFF.md; summarize the last state and up to three next actions.

## Stop

1. Rewrite HANDOFF.md with current state, completed work, next actions, validation, cautions, timestamp, and computer name. Keep it concise.
2. Update AGENTS.md only for durable rules or roadmap changes.
3. Run stop. It auto-stages tracked changes and safe text files. If unreviewed is returned, ask about those exact files.
4. Release the advisory lock only after the remote branch matches local HEAD.

## Safety

- On Windows, remove only `desktop.ini` files that Google Drive injects inside the resolved Git metadata directory before Git integrity checks.
- Never sync conversations, credentials, tokens, cookies, .env files, private keys, or authentication state.
- Never merge, rebase, force-push, discard changes, or delete user files automatically.
- Keep large Office and media files in Google Drive and ignored by Git.