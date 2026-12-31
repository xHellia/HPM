# Roadmap

## P0 — shared collaboration
- Research BMAD upstream workflows and license; document provenance before copying any implementation.
- Define configuration schema and provider capability contracts.
- Implement connect/discovery and resumable bootstrap for Linear + GitHub.
- Implement context, planning, execution, review and handoff skills.
- Verify actual ChatGPT and Codex packaging and permissions.
- Test against disposable projects before migrating existing projects.

## P1
Local provider, GitHub Issues and Markdown profile, optional Figma, provider migrations.

## P2
Third-party providers and clients, extension contracts.

## Acceptance scenarios
- Cloud initializes a new project; local client resolves the same native IDs and reads its decisions and tasks.
- Local initializes first; cloud discovers the same project after shared configuration is published.
- Repeated connect creates no duplicates.
- Missing access or ambiguous identity stops mutation and requests clarification.
- Interrupted bootstrap can resume without duplicating resources.
- Agent A hands off a task; agent B sees the latest outcome, evidence and next action in a new session.
- Public repository contains no credentials or unapproved private metadata.
- Removing HPM leaves all project data usable.
- Local-only mode explicitly reports that remote agents cannot see unpublished data.

No scenario is considered passed until actually exercised.

## Pilot 0.1.0 acceptance

The automated suite exercises two independent Python clients against in-memory API responses. It covers discovery, repeated connection, partial reads, missing approval, duplicate links, public disclosure, lost replies after each bootstrap write, stale revisions, ownership, decision updates and handoff recovery. The original resolver tests remain in place.

Before rollout, run both initialization directions in separate disposable projects using actual cloud ChatGPT and local Codex. Verify the same GitHub repository ID, published revision, workspace, team, project and context IDs. Check task state, evidence and next action in a fresh session. Reconnect twice and count native resources. Verify a failed permission check and recovery after an interrupted bootstrap. Confirm removal leaves native data readable. Record evidence per client. See [pilot instructions](pilot.md).

Live acceptance remains open. The pilot covers the shared profile only. Local-only visibility, provider migrations and optional design integration remain P1.

## HPM 0.2 capabilities

Implemented in HPM 0.2 (see recorded verification scope below):
- Deterministic generated agent entry points and project-owned rules scaffolding;
  preview, checksummed managed sections, drift detection and repeat generation.
- Explicit native-ID adoption audit/prepare and mapping-only upgrade path;
  no GitHub writes on prepare. Existing schema-1 bindings remain readable.
- Published schema-2 workflow maps with optional review/blocked states.
- Connector-driven optional Figma workflow; no Figma adapter yet.
- Linear remains the project knowledge/task source; Notion integration is out of scope.

## HPM 0.2 verification status

Accepted functional cross-client recovery (owner-approved):
- The controlled private artifact received owner acceptance after cloud-to-local
  handoff, local implementation and cloud verification.
- An existing private schema-1 project was upgraded to schema 2 through a PR.
  Native IDs, task history and documents were preserved; two subsequent readbacks
  returned unchanged resource counts.
- A fresh local Codex session independently recovered context and decisions.
  Local process provisioning failed in that session; the invoking local session
  passed the artifact test, and the instruction generator reported zero changes.
- A new cloud ChatGPT session recovered the same published context, instructions,
  accepted work and local handoff directly from GitHub and Linear; the artifact
  test passed in cloud execution. Prior conversation summary was available,
  so strict memory-disabled cloud isolation is not certified.
- The owner accepted the results and authorized HPM 0.2.

Remaining distinct verification scenarios (not passed by this release):
- Actual application of cloud project instructions through host settings.
- Strict isolation from prior cloud chat memory.
- Adoption of an unbound project and actual Linear mutation permissions, protected
  branch enforcement, reverse bootstrap and interrupted live writes.
- Figma real-task acceptance, migration fidelity and reversible detachment.

Audit each existing project read-only before owner-approved adoption. Preserve
native data, project-specific CI, safety, acceptance and design rules, and verify
the actual pilot/migration before wider rollout. Local-only and other provider
profiles, richer state policy and machine-readable design bindings remain planned.

## Historical HPM 0.3 acceptance scenarios

- Legacy reconnect keeps its exact protocol and entry points. Updating a
  schema-2 binding preserves every native ID and logical state mapping.
- Offline preview is read-only and applying it requires a matching review
  hash. Detect drift, changed review inputs and unsupported configurations.
- Reconcile project instructions during adoption and upgrade. Preserve
  project-authored rules and require review of semantic changes.
- Verify the packaged CLI and both cloud distribution paths.
- Live verification remains separate: ask two clients to update one existing
  project. Check release discovery, one shared PR, owner decisions, unchanged
  constraints, successful CI, provider readback and no duplicate work on retry.

## HPM 0.4 acceptance scenarios

- A design discussion using supplied context triggers no provider reads.
- A continuing session reuses verified rules and reads only needed current
  records; no unconditional main-SHA or state-map poll.
- A new session without verified context can recover identity before project
  work; mutation and acceptance recheck affected resources and constraints.
- Roles switch within a conversation, preserve native task ownership and
  cannot authorize human acceptance.
- A 0.3 project upgrades with schema 2, native IDs and user-authored rules
  preserved. A second upgrade preview reports no changes.
- Live client routing, context size, latency and usage savings remain
  observations to collect during real project work; no new sandbox pilot.

## HPM 0.4.1 acceptance scenarios

- Same-protocol patch updates only generated entry files and necessary active
  version pins. The schema-2 binding stays byte-identical, including IDs and states.
- The ordinary update preview reads only selected entry files and does not call
  the instruction audit. A repeat update has zero changes.
- Routine generation preserves a previously installed 0.4.0 entry point.
- Full reconciliation is requested separately. No Linear or Figma reads, extra
  tasks, app builds or PR/CI workflows by default; keep actual project policy.
- Verify real client behavior and usage during actual project work.

## HPM 0.5 acceptance

During real project work verify these three scenarios:
- A new cloud chat uses the persistent HPM Context pointer to get current
  Linear context; discussion needs no provider calls.
- Cloud plans a task, local Codex implements and hands off, and a new cloud
  chat reads the reported result exclusively through Linear.
- Targeted local migration preserves existing data and can be repeated
  without writes. No new document or automatic project migration.

No new sandbox or compulsory token measurement. Other behavior requirements
remain part of the protocol; simulated automation does not prove live host
usage, connector capabilities or subscription usage.

## HPM 0.5.1 acceptance

- An A → B → A sequence preserves three events. Retrying the last report
  leaves one copy. Editing a prior comment cannot falsely confirm delivery.
- Reject future versions, ambiguous headings and invalid new state maps.
  Keep an already synchronized 0.5 project unchanged on repeat.
- Prefer active matches over closed ones. Regression work links to completed
  work without changing it. New projects require a verified mapping.
- A brief recovery returns at most five active task headers regardless of
  project size. No project or document inventory is needed for known IDs.
- Load cloud role guidance only as needed. Verify connection choice in real
  use when several accounts are available. Keep the earlier live checks open.

## HPM 0.5.2 acceptance

- One Linear entry point exposes the bound protocol, separate client instructions
  and shared work pointers. Topic documents do not select protocol versions.
- Explicit audit reports stale references without changing records. Reviewed
  cleanup affects one document and stops on stale input. Preserve independent
  version numbers, historical sections, linked targets and the binding.
- Patching from 0.5.1 preserves the YAML and cloud entry point. Reapplying
  makes no changes. Ordinary work does not trigger a documentation scan.
