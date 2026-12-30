---
name: hpm-context
description: Recover missing project context or get current project state with only the necessary provider reads.
---
# Context

Use references/routing.md in the coordinator's directory. If the current
request can be answered using supplied or already known context, do not call
a provider. If the user needs current status, fetch the relevant Linear
record. If identity or applicable rules are missing, follow providers.md
to recover the published binding, native IDs, relevant instructions and
context index. Use task ID --latest for a known task. For an absent or closed active pointer
prefer context --brief and distinguish recent results from current work.
Reserve full context inventory for explicit requests.
Local clients read GitHub evidence only when it matters for implementation; cloud uses the separate Linear-only workflow. Choose partial reads;
avoid all-task histories and repeating stable data. Reuse verified context
in the session until a relevant change or uncertainty requires refresh.
Before mutations, verify affected native objects and current constraints.
Return the requested state, objective, blockers and next action as applicable.
Distinguish known, stale and unverified information. Record authorized
decisions at the primary source; no parallel memory file.
