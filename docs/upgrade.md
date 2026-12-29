# HPM 0.4.1 · Update

Update HPM with the smallest sufficient operation. The owner request
“Обнови протокол HPM” authorizes the ordinary HPM update within existing
project policy. It does not trigger project recovery, adoption, an instruction
audit, application work, or a change to project-owned requirements.
A package refresh alone never edits a project.

## 1. Resolve the release and project

Resolve the requested release first. For an unspecified version read the
official latest stable release at https://github.com/xHellia/HPM/releases/latest.
Use its tagged upgrade guide and compatible update tool or template. This
guide supersedes earlier update procedures for this target. No downgrade,
unreviewed release or branch-tip substitution. An already installed compatible
release may be used after its identity is established.

Identify the project by its known repository or local Git origin and saved
.hpm/project.yaml. Compare the binding's repository identity with the selected
target and preserve its native identifiers and state mapping. Read current
Git status for the affected checkout and applicable instructions governing
these edits. In the cloud use the current published target files and base
revision; locally use the checkout and sync once when publication or project
policy requires it. Skip unrelated records and worktrees.

**No Linear or Figma read is required by HPM for an instruction-only update
of an existing valid binding.** Never enumerate projects, issues, comments,
documents, state maps, design files or CI history for this purpose. A binding
conflict, missing binding, required project-specific check or actual provider
change may require narrowly scoped additional access. Full recovery or audit
is a separate, explicitly requested workflow. Resolve only the affected
blocker. Do not change a published binding to repair an identity mismatch.

## 2. Apply the small update

For release v0.4.1 the wire protocol remains "0.4", schema 2. Preserve
.hpm/project.yaml byte-for-byte when it already uses 0.4. From 0.2 or 0.3
change only protocol_version to "0.4" (keep all other bytes and mappings).
A schema-1 binding still needs a distinct reviewed schema-2 migration.

Read only AGENTS.md, .hpm/chatgpt.md, .hpm/project.yaml, .hpm/rules.md and
any already-managed optional entry point, plus applicable edit/publication
rules if not already known. Preview and replace intact HPM-managed
sections with the target release's template. Recognize previous canonical
templates (including v0.4.0); reject unknown or edited managed sections.
Preserve all text outside managed sections. Update an unambiguous active
HPM-only version pointer if it still pins the previous release in a file
already needed for this update. A version-only pointer update falls within
the requested update; never change project behavior or historical records.
No search through the repository, Linear documentation or old tasks for
version mentions. If an applicable legacy instruction forces extra reads,
mention it and propose a targeted fix for separate approval; keep the
current project-specific rule. No mandatory duplicate analysis or
reconciliation. See reconciliation.md for a separately requested audit.

Prefer the deterministic offline CLI from the selected release root or
packaged scripts directory:

    python -m core --repo owner/example upgrade --project-dir PATH --diff
    python -m core --repo owner/example upgrade --project-dir PATH --write --reviewed REVIEW_SHA256

Use the review_sha256 from the exact preview after inspecting the diff.
The hash guards the touched inputs; it is not a request for extra owner
approval. The explicit update request suffices for this mechanical change
unless project policy requires approval. Supply identical optional --source
arguments only for additional relevant files. The CLI reads a bounded set
of entry files, does not connect to providers or run an instruction audit,
does not edit project-owned text/pins, and does not publish. It reports
candidate outdated pin locations in the inspected files; only active
pointers needed for this update matter. The agent may update those directly
in the same authorized change. Use the exact managed-block format from
customization.md for cloud edits; verify original bytes and checksums.
For partial or conflicting updates, inspect the affected files before retry;
do not discard local work, force-push or overwrite unknown content.

## 3. Publish if required and stop

Follow only the project's actual branch, publication, CI and acceptance
requirements for these instruction files. HPM does not prescribe Git
branching, PR creation, CI, an app build or a Linear task for an update.
If policy requires a PR, use or reuse one scoped update PR; check its head
and relevant status once, resume only missing work and let configured CI
run. Do not launch extra tests or rerun project/provider test suites unless
the project's actual policy or user requires them. Do not create an issue
or handoff solely for a version bump; update an already selected native
record only if explicitly required or requested. No automatic version-link
updates in Linear. If no policy requires PR, use the project's usual
authorized Git process; do not force direct pushes or bypass protection.

Validate the resulting diff, intact managed blocks, unchanged IDs/config
and applicable policy. Use the CLI apply readback or a single equivalent
preview/readback, not multiple full context recoveries. When a matching
result is already published, a second client needs only to sync its
affected checkout or verify its entry point. Return immediately if no
change is needed. Never rebuild or rescan other checkouts by default.
Report target version, changed files, publication or local state and any
pending host activation/required checks in a short summary. Do not claim
plugin installation or cloud project activation from a repository edit.
