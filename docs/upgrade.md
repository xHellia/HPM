# HPM 0.4 · Upgrade and instruction reconciliation

Applies to local and cloud clients. The project owns its binding and rules.
An explicit request like “Обнови протокол HPM” starts this workflow in the
current project. A routine reconnect, plugin refresh or new release never does.
A request to audit or reconcile only stays read-only unless editing was requested.

## Resolve once, coordinate both clients

1. Identify the target project from its explicit URL, Git origin or verified
   project binding. Distinguish the project repository from xHellia/HPM, the
   protocol source. Verify the published default branch, SHA, binding, repository
   ID, Linear workspace/team/project/context IDs, backlinks and exact workflow
   states using providers.md. Read current project rules, applicable client
   instructions, HPM Context and any existing upgrade task/handoff. Missing binding means discovery
   or adoption, never an automatic bootstrap. Stop dependent work on conflicts.
2. For an unspecified target read the latest stable GitHub Release of
   https://github.com/xHellia/HPM. Ignore drafts and prereleases. Resolve its tag
   to a commit and verify plugin.json, protocol and upgrade guide agree. Pin
   that revision for this run. Use an explicitly requested supported stable
   target instead when given. No automatic downgrade, branch-tip substitution
   or unreviewed version jump. For this release use v0.4.0, protocol "0.4",
   schema 2. Readers before 0.4 cannot parse a 0.4 binding. Use the release tools or
   its tagged docs and templates directly if the installed plugin is older.
   Report client installation separately from the project version. If the GitHub Release cannot be verified, report the missing evidence rather than assuming a local copy is latest.
3. Check pending local changes/worktrees, current owner, open PRs, active issues
   and latest handoffs for the same upgrade before writing. Use one writer.
   If a matching PR exists, review its diff and CI, report its status or resume
   only authorized missing work with the writer. No competing branches, issues
   or repeated handoffs. When the project requires a PR and the request authorizes project edits, prepare it under that policy. If a new branch is needed, prefer a single deterministic
   branch hpm/upgrade-0.4 under project policy. Create only if absent, never
   force-push. Recheck branch, task and base revisions immediately before writing.
   If another client won the race, reload and reuse its result.
4. On current 0.4 verify the published files, remaining active version pins and pending review. If consistent,
   return "already current" with evidence and no writes. If only a local checkout
   is behind, sync safely under its project policy, preserving uncommitted work
   and local-only rules. Do not generate a second migration. An interrupted
   upgrade requires inspection of the partial diff and a fresh preview.
   A local unpublished update cannot be discovered by another client remotely.

## Reconcile project instructions

Run this review for existing-project adoption, upgrades and explicit instruction
audits. Compare the target protocol and generated entry point against all
applicable project-owned text, including unmanaged AGENTS.md sections, rules,
bootstrap, engineering governance, nested agent files, local overrides and
linked build, security, design and acceptance instructions. Follow relevant
links once per revision. Note cycles and missing references. Do not treat
the two generated client copies as duplication. Never publish private local
content or credentials in the review.

For each rule or group with identical scope, record source path/section,
meaning, authoritative destination, classification and proposed disposition
in the review or PR. Compare requirements, exceptions, scope and enforcement,
including equivalent wording in different languages. Use these five classes:

| Class | Disposition |
| --- | --- |
| Covered by HPM | Cite the exact target rule. Propose replacing the redundant text with a pointer. |
| Partial overlap | Keep stricter requirements, exceptions and project-specific details at their authoritative source. Link the shared part. |
| Project-specific | Preserve, including safety, architecture, ADRs, approvals, protected branches, CI, design and local-only setup. |
| Conflict | Describe both requirements and effects. Preserve both and stop the affected change for owner resolution. |
| Obsolete | Provide evidence and propose retirement. Preserve until approved. |

The agent must perform semantic review even when the CLI reports no matches.
Keep uncertain rules and flag them. Prefer one source per rule and short
pointers from .hpm/rules.md. Preserve every required entry point. Do not
discard a bootstrap file solely because it links back to AGENTS.md.
Include specific replacement text or a suggested diff for each proposed consolidation, with a pointer to the retained rule. After approval of the proposed consolidation, edit only authorized passages
outside managed blocks, verify the destination and inbound links, and include
the changes in the same project PR when possible. A generic update request
permits preparing the protocol diff and proposing consolidation. It does not
authorize deleting project-owned rules, relaxing constraints or bypassing
project review. Keep unresolved cleanup explicit.

For 0.4, check for project-owned instructions that force GitHub/Linear reads
on every conversational turn, full task inventories, or loading unrelated
documents before every task. Propose intent-based wording using routing.md
while retaining explicit mandatory safety, branch, CI and acceptance checks.
A general default can be consolidated only under the project's approval
policy. If a stricter rule remains, report its practical cost; do not silently
relax it. Protocol migration itself does not require an application rebuild
unless project CI or policy requires it. No separate migration task is needed
when an existing PR or native work record suffices.

## Prepare the update

Schema 2 / 0.2 or 0.3 to 0.4 changes only protocol_version in the binding. Keep the
schema, all native IDs, provider choices, comments and state map. Preserve
project-authored content outside the generated sections. Review old active
version pins in project rules, bootstrap, client settings and Linear context.
Update applicable pointers under the project's approval policy, leaving
historical records intact. Check in-flight clients for compatibility before
merging. Schema 1 / 0.1 first needs an owner-reviewed native state map using
the prepare workflow in adoption.md. Never guess states or create new resources
for a version upgrade.

Local CLI from the pinned release root or packaged scripts directory:

    python -m core --repo owner/example upgrade --project-dir PATH --diff
    python -m core --repo owner/example upgrade --project-dir PATH --write --reviewed REVIEW_SHA256

Use the preview's review_sha256 after reviewing the changes. Repeat the same
optional --source docs/OTHER.md arguments on both commands. To inventory an
unbound or bound checkout without changing it:

    python -m core reconcile --project-dir PATH --source docs/OTHER.md

These offline tools do not verify provider access, issue ownership or Git
state, publish files, rewrite project-authored rules or certify semantic
equivalence. Inventory lists repeated lines, English/Russian topic hints and
legacy pins in conventional files plus explicit sources. Inspect other
relevant documents separately. The review hash covers inputs and generated
changes, not owner authorization. Local multi-file writes are not atomic.
Use a clean branch or isolated worktree and inspect the diff after failures.

Cloud clients follow the same steps using authorized connectors. Compare
the original bytes and SHA, validate markers and checksums per customization.md,
replace only the version scalar and generate the target block for AGENTS.md,
.hpm/chatgpt.md and already-managed optional clients. Preserve all other bytes.
An unknown managed template, conflicting identity, edited block, stale revision
or missing verification capability stops the affected write. Hand off the
preview to a capable client if necessary. Never claim local checkout changes
or activation in ChatGPT settings from repository publication alone.

## Verify and hand off

Follow the project's PR, CI and approval requirements. Show the instruction
review, before/after versions, preserved constraints and remaining decisions.
Before merge verify only intended files changed, IDs and states are identical,
links resolve, and a second preview has zero generated changes. After merge,
read back the published commit and reconnect against native providers. Check
the context index and any active version pins. Update the existing native task
with evidence, pending actions and owner acceptance when authorized. Distinguish
a PR awaiting review from a published update, local sync, plugin installation
and host instruction activation. If a rollback is requested, review a revert
of the migration diff against current work and restore corresponding active
links. Do not reset a worktree, delete native records or force-push.
