# Changelog

## [0.5.2](https://github.com/xHellia/HPM/releases/tag/v0.5.2) — 2026-12-31

- Make HPM Context the sole Linear protocol entry point. Keep the project binding authoritative.
- Separate cloud and local guidance in new contexts. Keep historical evidence and independent document versions.
- Add an explicit read-only Linear document audit and reviewed single-document cleanup.
- Preserve protocol 0.5, schema 2, and the existing cloud entry point. No background document scan.

## [0.5.1](https://github.com/xHellia/HPM/releases/tag/v0.5.1) — 2026-12-30

- Keep handoff events ordered and distinguish retries from a return to a prior result.
- Validate new mappings and guard cloud sync against ambiguous sections and unknown versions.
- Distinguish active and closed issues, support explicit regression references.
- Bound brief context, resolve published records directly and read the latest handoff selectively.
- Restore optional cloud role guides and clarify multi-connection routing.
- Keep existing 0.5 YAML unchanged. Upgrade the local entry point only on request.

## [0.5.0](https://github.com/xHellia/HPM/releases/tag/v0.5.0) — 2026-12-29

- Separate Linear-only cloud entry point from local engineering workflows.
- Keep an explicit persistent Linear HPM Context pointer and minimal cloud binding.
- Use bounded scoped duplicate search; no full task scan for ordinary creation.
- Preserve schema 2, IDs, history, state mapping and user-owned instructions.
- Keep standard automated verification; defer real client acceptance to project use.

## [0.4.1](https://github.com/xHellia/HPM/releases/tag/v0.4.1) — 2026-12-29

- Separate the targeted update workflow from project recovery and instruction audits.
- Avoid routine provider reads, task creation, app builds and extra PR/CI procedures for instruction-only updates.
- Keep the protocol 0.4 binding byte-identical for patch updates and retain the previous generated template.
- Respect project-specific constraints and preserve project-owned text.

## [0.4.0](https://github.com/xHellia/HPM/releases/tag/v0.4.0) — 2026-12-28

- Route by intent and fetch context on demand.
- Add six optional functional roles inspired by BMAD.
- Add compact context and latest-handoff CLI outputs.
- Preserve older templates and schema 2; support reviewed migration from 0.2/0.3.
- Keep existing project rules, provider identities and acceptance authority.
- Leave live routing and usage evaluation to ordinary project work.

## [0.3.0](https://github.com/xHellia/HPM/releases/tag/v0.3.0) — 2026-12-28

- Add a shared upgrade skill and instruction reconciliation for existing projects.
- Keep schema 2 for protocol 0.3. Preserve earlier bindings on reconnect and
  retain the legacy managed template for clients working on those projects.
- Add offline inventory and guarded local upgrade previews. The agent reviews
  semantic overlaps and proposes consolidation under project policy.
- Coordinate one upgrade across clients. Document publication, installation,
  host settings and local sync separately. Live two-client validation is pending.
- Keep the README focused on current usage and installation.

## [0.2.0](https://github.com/xHellia/HPM/releases/tag/v0.2.0) — 2026-12-27

- Add Linux/Windows CI verification and deterministic archive/contract tests for
  all four distributions.
- Record a controlled schema-1 to schema-2 PR upgrade and repeated cloud
  readback without duplicate resources; preserving native IDs and existing records.

- Add agent-neutral instruction templates and an offline preview/apply generator
  that preserves project-specific instructions and detects managed-block drift.
- Add an explicit read-only native-ID adoption audit, approval-gated Linear
  backlink preparation and pending GitHub configuration for PR review.
- Add schema 2 with a persisted workflow mapping, optional review/blocked and
  reviewed mapping upgrades while retaining schema 1 support.
- Recognize standalone Markdown repository links and reject incomplete project
  team pagination.
- Add optional connector-driven Figma workflow and a Linear-first documentation
  policy; no native Figma adapter or Notion integration.
- Add reproducible native ChatGPT account packaging with final HPM identity,
  GitHub/Linear app bindings and optional separately connected Figma workflow.
  Keep the portable package provider-client independent.
- Functional local and cloud recovery of the upgraded binding, handoff and verification artifact accepted by the owner. Strict cloud memory isolation and host instruction activation remain unverified. Unbound adoption, reverse bootstrap, interrupted live writes, Figma and detachment require separate project-specific verification.
- Adopt the MIT license for HPM and include the license in all future installation archives.

## [0.1.0-alpha.1](https://github.com/xHellia/HPM/releases/tag/v0.1.0-alpha.1) — 2026-12-27

First pilot prerelease. **Joint operation of cloud ChatGPT and local Codex through live Linear and GitHub remains unverified.**

### Added

- Strict schema 1 for protocol 0.1 and the Linear + GitHub provider profile.
- GitHub REST and Linear GraphQL adapters with typed failures, paginated discovery and native ID checks.
- Resumable, approval-gated bootstrap with separate public disclosure approval and readback of both providers.
- A Python CLI for context recovery, task planning, decisions, state changes and handoff evidence.
- A local Codex marketplace, a portable plugin and a standalone ChatGPT skill. The build produces three ZIP archives.
- A pilot guide, technical audit and tests for interrupted writes, ownership, stale revisions and cross-session recovery.

### Fixed

- Contradictory identity records now stop discovery. A name or repository URL alone cannot authorize adoption.
- State mapping cannot bypass acceptance by assigning a completed Linear state to another logical state.
- Packaged skills now include their protocol, templates and supporting workflow references.

### Verification and limitations

The 22 tests passed on Python 3.12 and 3.15 using simulated API responses. The local Codex plugin was installed and enabled in an isolated profile. The cloud skill passed local validation. Live connector access, cloud installation and the two-way acceptance run are pending. The pilot supports a single writer and a writable GitHub default branch. See the [pilot guide](docs/pilot.md).
