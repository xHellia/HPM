---
name: hpm-connect
description: Discover, initialize or reconnect an independent project using HPM and its selected providers.
---
# Connect

Follow the Connect section of the HPM protocol and the provider rules in the coordinator's `references/`. Inspect repository configuration and existing instructions. Resolve native repository identity and search Linear for verified links before creating anything. Read existing bindings first. Ask only for missing access, ambiguous identity or required workspace/team choices.

Default to Linear tasks and documents plus GitHub repository when available. Do not silently switch to local storage. Local-only is an explicit choice and does not imply cloud visibility.

For protocol updates use hpm-upgrade. For existing-project adoption reconcile instructions using the coordinator’s references/reconciliation.md before proposing edits. Use the packaged `project-v2.yaml` (legacy schema 1: `project.yaml`), `context.md`, `agent.md` and `rules.md` templates. Follow the customization contract to generate AGENTS.md and the cloud entry point as part of setup; never assume a plugin installation activates project instructions. Preserve existing instructions. Never publish private metadata without approval. Re-read native identifiers and links after writing; distinguish local changes from published changes. If interrupted, rediscover existing resources and resume. Report actual bindings and unresolved steps.

Start with read-only discovery. Require explicit authorization of native IDs,
scope and publication. For an existing unbound project use the adoption
workflow in `references/adoption.md`: audit read-only, confirm the exact
native project ID, preserve its description and records, and prepare binding
and agent instructions for approved branch/PR publication. Do not adopt by
name. For new projects use an explicit verified state map with `connect --prepare --approve --mapping ...` and publish the binding
and generated instructions together according to the branch/PR policy. A pending configuration is not a verified connection.
Persist the explicit workflow mapping for schema 2; review/blocked may remain
unmapped. Stop on incomplete discovery, missing access, invalid configuration
or conflicting backlink. Never repair an existing binding automatically.

After publication verify the native IDs and generated files. For protocol 0.5 synchronize the existing Linear HPM Context cloud binding using the targeted sync-cloud command in upgrade.md. Preserve existing context text and add only relevant cloud product rule pointers. Apply the cloud
entry point through supported project settings; report pending activation if
the host cannot apply it. Do not introduce Notion or a duplicate knowledge store.
