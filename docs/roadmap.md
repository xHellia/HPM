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
