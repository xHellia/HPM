# Local context loading and optional roles

HPM 0.5 uses progressive disclosure. Classify the user's actual intent before
loading a workflow or connecting to any provider. A question in a project
chat does not by itself initiate project work. Cloud clients follow cloud-linear.md and never access repositories or technical integrations.

## Choose the smallest sufficient context

| Request | Default reads |
| --- | --- |
| Explain, brainstorm, compare, discuss supplied text or screenshot | Existing conversation and supplied material only |
| Continue discussing an already understood design | Existing verified context; Figma only if the current artifact must be inspected |
| Look up current requirements, task status, priority or decision | The relevant Linear record and useful linked evidence |
| Inspect or implement code | Relevant local files/Git state or GitHub; Linear for task scope and acceptance as needed |
| Edit a Figma design | Verified design authorization, relevant task, current Figma target and applicable rules |
| Connect, explicitly recover missing context or resolve conflicting identity | Full binding and native-provider verification |
| Explicit HPM update | Target release, affected entry files and applicable publication policy only; see upgrade.md |

For an update use the targeted local workflow before context recovery. Synchronize the precise existing cloud context once after protocol 0.5 publication, without broad provider reads.

With a verified project binding and sufficient current session context, fetch
only the named object, missing section or material change. Reuse previously
read immutable content by revision. Do not check main SHA, state mappings,
document inventories, latest handoff or releases on each turn. New chats can
answer from user-provided material too. Before actual project work in a new
session with no verified context, recover identity, applicable project rules
and the relevant task/decision; defer unrelated records. A request for current
state needs a current read of that state. Never present cached status as live.

Keep already verified identity, source links, applicable rules and observed
revisions in available session context. No separate persistent cache, mirrored
task tree, service, database or mandatory polling is required. After context
loss, switching project, conflicting IDs, changed binding or uncertain scope,
restore the relevant authoritative context. If a mutation, publication,
acceptance or safety-sensitive judgment is requested, revalidate the affected
object and current applicable constraints with the live source. On uncertainty
about project identity or critical rules, recover the missing binding/rules
first. For a repository write follow repository and branch policy; for a
Linear write verify project, task or document, owner, state and revision;
for a Figma write verify native file/node and project design/acceptance rules.
Do not skip project-specific mandatory checks. Read known task or document by
ID rather than retrieving full project history. Fetch the latest relevant
handoff and follow links only when needed. Paginate fully when uniqueness or
exhaustive discovery is required. Handle missing required access by stopping
the affected operation and helping with independent work.

A stable binding does not prove task state, branch head or design freshness.
Conversational advice can proceed even when provider access is missing.
An approved decision, changed scope, implementation result or handoff must
be persisted in its authoritative project source when authorized. Do not
create tasks or write handoffs for ordinary conversation.

## Roles

Load a role reference only on request or when useful; one agent can use several perspectives sequentially. Do not classify or announce a role for every message. Switch on user request or when the next activity changes.
Roles are perspectives with focused workflows, never additional permissions,
mandatory personas, separate model calls or new Linear team members. Load the
selected role reference only when it helps the work. In a package, these files
live in the coordinator's references directory; in the repository, in
docs/roles/. Keep transitions conversational and proportionate.

| Role | Default focus | Reference |
| --- | --- | --- |
| Business Analyst (Mary) | Explore problems, domain and alternatives | analyst.md |
| Product Manager (John) | Product outcomes, requirements, priorities | pm.md |
| Product Owner (Sofia) | Refine backlog, criteria, readiness and acceptance evidence | po.md |
| UX Designer (Sally) | User flows, usability and design | ux.md |
| System Architect (Winston) | Boundaries, contracts, tradeoffs and ADRs | architect.md |
| Developer (Amelia) | Implement, verify, review and hand off | developer.md |

HPM coordinates role selection and task workflow. The user may invoke a role
by name or title. Do not fabricate collaboration between agents. Independent
review or delegation is optional when authorized/available; roles by
themselves never launch agents. Product Owner is an agent role and cannot
exercise the human owner's authority. Native ownership and permissions stay
unchanged. See docs/bmad-research.md for provenance.

## Scale of work

For a small change use the relevant task and direct implementation/review.
A feature may need requirements, UX, architecture and refinement, according
to actual uncertainty and impact. For an initiative define objectives,
milestones and near-term tasks. Preserve existing approved constraints;
avoid separate deliverables when a focused update to an existing source will
suffice. Reuse the latest handoff for cross-client continuity.

## CLI

The optional CLI remains explicit and verifies the shared binding on online
invocation. Use the host's targeted reads for already verified sessions when
available. When full recovery is needed, use these shorter model-facing outputs:

    python -m core --repo owner/example context --brief
    python -m core --repo owner/example task ISSUE_ID --latest

Prefer `task ID --latest` for a known task. It stops at the newest exact
handoff in creation order. For missing or closed pointers use
`context --brief`, which returns the index and up to five recently updated started
tasks in the bound project and team, with `has_more`. Report the last
completed result separately. An empty active list says nothing about backlog.
Reserve the full `context` command for explicit inventory. Online CLI
calls still verify the published binding. Use host reads by ID when
already verified. Network calls and model-visible output have different costs.
