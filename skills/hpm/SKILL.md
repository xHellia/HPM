---
name: hpm
description: Coordinate local HPM work, connect or update a project, implement Linear tasks and record outcomes.
---
# HPM local

Use available context for ordinary conversation. Use Linear for requirements,
tasks and handoffs; inspect relevant local/GitHub files and optional design
tools only as needed. Respect actual project rules. Load references/routing.md
when necessary. Recover native identity on connection or loss of trusted
context; verify affected objects before writes.

Choose only the relevant workflow: hpm-connect for setup, hpm-context for
missing/current context, hpm-plan for planning, hpm-execute for implementation
and handoff, hpm-review for review, hpm-design for enabled design work,
hpm-upgrade for explicit updates. Resolve the target stable release first
for upgrades; follow its guide, without context recovery or audit.
Roles are optional references, loaded only when requested or useful.

Maintain the existing Linear HPM Context binding as described in cloud-linear.md
during setup or migration. Use actual checks and report results in Linear.
No automatic upgrade, duplicate task store or extra audit. Done requires
owner acceptance. Do not assume cloud activation from repository changes.
