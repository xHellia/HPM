# HPM 0.5 · targeted local upgrade

The local Codex performs explicit updates. The cloud product client never
checks releases, accesses repositories or publishes bindings; it can request
local work via Linear when authorized. An explicit owner request authorizes
mechanical changes within existing project policy. No routine audit, duplicate
analysis, new task, extra application build or CI run is prescribed by HPM.

## Update repository files

Resolve the requested stable release (latest stable if unspecified), use its
tagged guide and compatible CLI/template. Identify the repository by the
existing verified binding or Git origin. Check the affected checkout and
applicable publication requirements only. Preserve local edits.

Schema 2 remains unchanged. Upgrade protocol_version from 0.2, 0.3 or 0.4
to "0.5"; keep all other YAML bytes, provider IDs and workflow states.
Schema 1 needs a distinct reviewed mapping migration as before. The managed
local and cloud entry points now differ; .hpm/chatgpt.md points directly at
the native HPM Context ID and has no repository link. Preserve user-authored
sections and update only unambiguous active version pins in affected files.
If an old project-owned cloud rule demands repository verification, flag
it and use the Linear-only cloud boundary; propose a scoped cleanup.
Keep safety, acceptance, branch/CI and other project-specific requirements.

From the pinned release or packaged scripts directory:

    python -m core --repo owner/example upgrade --project-dir PATH --diff
    python -m core --repo owner/example upgrade --project-dir PATH --write --reviewed REVIEW_SHA256

Apply the exact preview hash. No additional owner confirmation for a routine
authorized update unless actual project policy requires it. The CLI changes
only local files and preserves all project-owned text. At 0.5 a repeat is a
no-op. Review just the affected diff and publish once according to project
policy. Reuse an existing update PR if required; no extra builds or polling.
An explicit audit remains separate (reconciliation.md).

## Synchronize the existing Linear context

After the binding is published, perform the one targeted Linear operation
needed for the new cloud entry point. Use the published binding to verify
the native project backlink and actual HPM Context document by ID. Read
existing content and synchronize only its HPM cloud binding section, using
the local CLI or equivalent authorized native operations:

    python -m core --repo owner/example sync-cloud --write

Omit --write only when a separate preview is requested.

The command verifies the repo ID, Linear workspace/team, selected native
project and existing context document; it does not enumerate projects or
issues, create documents or change workflow states. A second run makes no
write if the projection is already correct. A missing/conflicting record
blocks only cloud synchronization. Preserve existing text and pointers to
product requirements, active work and decisions. Add concise cloud-specific
product and acceptance rules to existing Linear context under project policy
only when needed; do not copy technical documentation. Keep provider binding
information limited to protocol version, context/project/workspace/team IDs
and the native state mapping. No new registry.

For cloud project instructions use two short lines with the document link or
native ID from .hpm/chatgpt.md:

    В проекте используется протокол HPM
    HPM Context: <Linear document link or ID>

The persistent pointer is the practical fallback when host identity is not
available. Verify a new chat during actual use; host activation and one-line
automatic identity resolution are not certified. A repository publication
alone does not apply host settings. Report the update and projection status
and any pending host activation. Do not create a competing upgrade.

For rollback, use a reviewed revert of the affected repository files and
restore/remove only the HPM cloud binding section if needed, preserving all
other Linear content and native IDs. Reapply the relevant host instructions
and compatible package. Do not reset unrelated work or delete native records.
