---
name: hpm-execute
description: Implement a native project task, verify results and persist a handoff for another agent.
---
# Execute

Use references/routing.md and developer.md. Read the selected native task and applicable project rules; recover full context only when missing. Confirm acceptance criteria, ownership and dependencies; avoid concurrent conflicting changes. Update native status when authorized. Implement only the agreed scope using actual available tools and the project-specific branch/PR/CI policy. Use hpm-design for explicitly enabled design tasks. Run proportionate tests and review the diff against criteria.

Use the coordinator's `references/handoff.md` and provider rules. Append one HPM handoff comment to the native issue with actual changes, evidence, unrun tests, blockers, published references and next action. Re-read the issue before setting review or blocked as appropriate; if the native state is unmapped, record evidence and keep its existing state. Do not claim remote visibility for unpublished changes or mark accepted work done without authorization.
