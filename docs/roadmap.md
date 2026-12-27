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
