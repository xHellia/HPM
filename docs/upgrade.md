# HPM 0.5.2 · targeted local upgrade

The local Codex performs explicit updates. The cloud product client never
checks releases, accesses repositories or publishes bindings; it can request
local work via Linear when authorized. An explicit owner request authorizes
mechanical changes within existing project policy. No routine audit, duplicate
analysis, new task, extra application build or CI run is prescribed by HPM.

## Patch from 0.5.0 or 0.5.1

Use the release's updated local package. Keep protocol 0.5, schema 2 and
the entire YAML unchanged. Preview and apply the managed local block below.
Review only applicable active pins. Existing cloud instructions and context
links stay valid. For an already synchronized project skip `sync-cloud`,
Linear discovery and task inventory. If a previous migration was interrupted,
finish only its missing steps. No change to project-specific release policy.
On rollback restore the affected entry point and previous package.

## Linear document review

This is an optional one-time operation for an agreed documentation
migration or an explicit audit. Skip it for normal patches. The local CLI
uses the published binding and existing project. It never creates an index,
opens linked URLs or reads tasks for this operation.

    python -m core --repo owner/example audit-context
    python -m core --repo owner/example audit-context --document DOCUMENT_ID

The first command scans active Linear project documents and returns IDs,
titles and candidate line numbers. The second reads just the selected
document and index and shows the proposed diff and review digest when
an edit is supported. Line zero refers to the document or its title.
Treat these as suggestions. Review ambiguous references and localized
wording manually. Preserve historical sections and task evidence. Flag
duplicated startup rules, links to obsolete HPM releases and cloud directions
to repository files. A linked engineering reference can remain for local use.

After explicit owner approval of the exact diff, apply one document at a time.

    python -m core --repo owner/example clean-context --document DOCUMENT_ID --reviewed REVIEW_SHA256 --write

The command can remove an HPM pin from recognized Ideas headings or
Engineering Governance link captions, scope a known legacy Bootstrap
instruction to the local client and add missing client guidance to the
index. It never rewrites arbitrary prose, issue history or links. Keep
product constraints intact. For other cases agree on exact edits separately.
Link topic documents to HPM Context where useful. No replacement version pin.

Synchronize a missing binding first. A changed revision invalidates review.
For uncertain writes, read the document before retrying. Recheck the
specific document after edits. For rollback reverse only the approved diff
against current content under the same project policy. No batch write.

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
only local files and preserves all project-owned text. After updating the entry points a repeat is a
no-op. Review just the affected diff and publish once according to project
policy. Reuse an existing update PR if required; no extra builds or polling.
An explicit audit remains separate (reconciliation.md).

## Synchronize the existing Linear context

Synchronize after publication on first migration to 0.5 or initial setup. Use the published binding to verify
the native project backlink and actual HPM Context document by ID. Read
existing content and synchronize only its HPM cloud binding section, using
the local CLI or equivalent authorized native operations:

    python -m core --repo owner/example sync-cloud --write

Omit --write only when a separate preview is requested.

The command verifies the repo ID, Linear workspace/team, selected native
project and existing context document; it does not enumerate projects or
issues, create documents or change workflow states. A second run makes no
write if the projection is already correct. Validate native states on a new
or changed projection only. An unknown version, ambiguous heading or
conflicting identity stops the update. Resolve with the appropriate client.
A ready projection confirms synchronization only. Host activation and live
permissions require separate evidence. A missing/conflicting record
blocks only cloud synchronization. Preserve existing text and pointers to
product requirements, active work and decisions. Add concise cloud-specific
product and acceptance rules to existing Linear context under project policy
only when needed; do not copy technical documentation. Keep provider binding
information limited to protocol version, context/project/workspace/team IDs
and the native state mapping. No new registry.

Prefer a direct document link with multiple Linear connections. The native
ID from `.hpm/chatgpt.md` also works. Select a connection when ambiguous.
Keep account-specific connection IDs out of shared project files.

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
