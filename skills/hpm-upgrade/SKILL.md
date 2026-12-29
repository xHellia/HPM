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

After publishing the protocol 0.5 binding, synchronize the existing HPM Context
projection once through sync-cloud. No duplicate Linear document. Provide the
owner the generated short cloud instructions with the context link/ID. Report
pending activation; do not open unrelated records or claim cloud activation.
Repeated updates stop when the affected files and projection are current.
Cloud clients request local work instead of updating repositories.
For explicit reconciliation use references/reconciliation.md only.
