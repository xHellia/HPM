# Linear work in the HPM cloud

Use this reference when current information or a native write is needed.
The separate cloud entry point governs access.

## Find the project

Read the exact HPM Context document using the saved Linear link or native
document ID. Confirm its actual native document and project identity
against the HPM cloud binding section and the selected connected account.
Keep that context in the session. A host-supplied stable project identity
may be used only when an independently verified persistent association
exists; no such host mechanism is required or assumed. If the context is
missing, a mismatched version/ID is found, or access is ambiguous, ask for
the direct context pointer or local migration. Do not enumerate all projects
or query the repository. The owner can persist the following in the
ChatGPT project's instructions:

    В проекте используется протокол HPM
    HPM Context: <direct Linear document link or native document ID>

The local client generates the same binding in .hpm/chatgpt.md. The owner
applies it using supported host settings; files alone cannot activate it.
One-line activation without a persistent identity is not guaranteed.

The existing HPM Context document includes a small machine-readable
section headed "HPM cloud binding" with protocol_version, workspace_id,
team_id, project_id, context_document_id and workflow_states. The local
client synchronizes it during explicit setup or migration; preserve the
rest of the document, which holds product pointers, active work and any
cloud-specific project constraints. Read applicable rules from this
document or its Linear links only. No mirror of engineering documentation.
Match actual returned document/project IDs, never just names. Treat the
metadata as a pointer, not new authorization. Use live native permissions.

## Read and plan

Use a known issue/document ID directly. For "where did we stop", follow
active work pointers; read current task state and latest relevant
HPM handoff comment by creation time. If no pointer is maintained,
request a bounded current active-work list within the verified project.
Read earlier history only when necessary. Do not retrieve repository
contents, PR details, check logs or technical verification even through
Linear's synced integrations. Technical evidence means what the local
implementer actually reports; a PR URL does not prove CI. Report missing,
stale or contradictory evidence; do not close a task without acceptance.

For a new task, first check any known candidate ID. Otherwise use scoped
server-side issue search/filter in the confirmed project, including closed
issues. Ask for just IDs, titles and statuses; retrieve descriptions for
relevant candidates. With the native connector prefer a project view and
a supported keyword/title filter (inspect field capabilities only if
needed). Search twice at most by default; inspect up to five candidates.
Never fall back to full pagination. If search fails or cannot be scoped,
say why and use a supported bounded alternative or ask for the target.
Reuse a matching active task. A new regression or scope expansion may
link to a closed matching issue; do not reopen it automatically. If no
convincing match, create the authorized task. A few duplicates are an
accepted tradeoff. After uncertain creation, look for the same task before
retrying; if the result cannot establish whether it was created, report
uncertainty. No audit during ordinary task creation.

For creation verify destination and relevant fields; for edits verify the
affected issue/document, current revision and applicable permission/owner;
for transitions verify applicable native state and acceptance. Do not
recheck unrelated mapping, history or documents. Record user-approved
product decisions in the existing Linear document. Use handoffs for local
execution; no mandatory separate summary or task just for discussion.

For an explicit Linear audit, search or compare selected tasks for likely
duplicate pairs. Report both IDs and evidence, never merge/delete them.
A wider inventory is appropriate only for an explicitly requested audit.
