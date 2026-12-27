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

## 0.2 development gates

Implemented in the development branch (local/simulated checks, not live approval):
- Deterministic generated agent entry points and project-owned rules scaffolding;
  preview, checksummed managed sections, drift detection and repeat generation.
- Explicit native-ID adoption audit/prepare and mapping-only upgrade path;
  no GitHub writes on prepare. Existing schema-1 bindings remain readable.
- Published schema-2 workflow maps with optional review/blocked states.
- Connector-driven optional Figma workflow; no Figma adapter yet.
- Linear remains the project knowledge/task source; Notion integration is out of scope.

Before migration: exercise live project adoption including lost replies, PR
publication with branch policy, generated instructions with real Codex and cloud
ChatGPT in fresh contexts, and a design-linked task with actual Figma access.
Verify cloud project instruction activation, both collaboration directions,
native resource counts and reversible detachment. Check preservation of existing
knowledge and specific CI, safety, acceptance and design rules. Local-only and
other provider profiles, richer state transition policy and machine-readable
design bindings are still planned. Retain native access without HPM. Publish
only after recording actual evidence and owner approval.

## Recorded development evidence

- The existing controlled cloud/local artifact received owner acceptance.
- An existing private schema-1 project was upgraded to schema 2 via PR, with
  all original native IDs, task history and documents preserved. Generated
  entry points were published; two subsequent read-only cloud checks returned
  unchanged project/document/task counts.
- This does not exercise unbound project adoption, a fresh independent local
  session following the upgrade, cloud project-instruction activation, reverse
  bootstrap, live interruption recovery, Figma, or detachment. Do not mark
  these gates passed or publish a production release on this evidence alone.
