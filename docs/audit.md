# HPM 0.1.0 pilot audit

Baseline commit `4ecfb5931eb048abb9f5b060976f7926d41c529f`. The six existing resolver tests passed before implementation. The pilot retains the original project ownership model and protocol 0.1. No external project was created, linked or migrated.

## Findings and changes

| Baseline finding | Pilot behavior |
| --- | --- |
| A project with contradictory discovery records could be selected without a saved binding. | The resolver rejects contradictory records and ineligible matches. Discovery checks workspace, team, archived records and pagination. |
| The configuration was illustrative. | A closed YAML schema validates the provider profile, native IDs and versions. Duplicate keys, aliases and unknown fields stop processing. |
| Provider operations were descriptions only. | Python protocols define the repository and collaboration interfaces. GitHub reads the published default branch and creates an absent binding. Linear supplies projects, documents, workflow states, issues and comments. |
| An interrupted setup lacked recovery behavior. | Rediscovery uses native links and stable client-supplied Linear IDs. Publication rechecks the project, context and GitHub revision. Readback confirms both services. |
| Task lifecycle lacked executable checks. | The CLI checks assignee, revision, state mapping and acceptance. A handoff is an issue comment. A new session reads the latest evidence and next action. |
| Skill references depended on source-tree files. | The build embeds workflow references, templates and the local CLI in a portable plugin. The standalone skill includes the cloud workflow without a Python dependency. |

## Evidence

- 22 tests passed on Python 3.12.16 and 3.15.2 with PyYAML 6.0.5. The test suite uses in-memory responses with the real provider adapters. It includes lost replies after each bootstrap write, duplicate discovery on a second page, public disclosure approval, stale revisions, ownership, state mapping and fresh-client recovery.
- 13 GraphQL operation documents validated against the published Linear SDK schema. This verifies query structure, not account permissions or live mutation behavior.
- The three ZIP archives passed integrity checks. The six plugin skills and the standalone skill passed the local skill validator. The local marketplace and portable plugin contained identical plugin files.
- Codex CLI 0.180.0-alpha.5.1 installed and enabled `hpm@hpm-pilot` in an isolated profile. The cache contained six skills. The packaged Python CLI displayed help and returned a typed access failure without credentials.
- The cloud skill was validated locally. Actual workspace upload, review, activation, connector scopes and two-way cloud/local collaboration remain unverified.

## Pilot decision

Ready for a controlled trial in disposable resources. The live acceptance scenarios in [pilot.md](pilot.md) remain open. GitHub writes require a writable default branch. Linear membership alone does not prove token write permissions. Native visibility can hide resources. Linear updates use read-before-write checks and GitHub creation is conditional on absence. Concurrent writers can still race. Serialize bootstrap and review uncertain responses before retrying.

The first profile uses Linear and GitHub with no design provider. Local-only operation, migrations and additional profiles remain outside this release. The maintainer subsequently approved the [MIT license](../LICENSE). See [provider rules](providers.md) and [acceptance criteria](roadmap.md).
