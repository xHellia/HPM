---
name: hpm-upgrade
description: Perform a local targeted HPM update or a separately requested audit.
---
# Local update

Resolve the target stable release first and follow its upgrade.md. Do not
run context recovery or a routine instruction audit. HPM 0.5 keeps schema 2.
Preview and update only the version scalar, managed entry points and necessary
active version pins. Preserve existing IDs, mapping and project-owned rules.
Use actual publication policy; no extra task, build or CI by default.

For a patch within 0.5 keep YAML intact and skip provider recovery and sync
when the cloud binding is already set up. On first migration to protocol 0.5
synchronize the existing HPM Context once after publication via sync-cloud. No duplicate Linear document. Provide the
owner the generated short cloud instructions with the context link/ID. Report
pending activation; do not open unrelated records or claim cloud activation.
Repeated updates stop when the affected files and projection are current.
Cloud clients request local work instead of updating repositories.
For an explicit Linear documentation audit use audit-context and the
procedure in upgrade.md. Never scan or clean topic documents on a routine
patch. Use references/reconciliation.md for local instruction review.
