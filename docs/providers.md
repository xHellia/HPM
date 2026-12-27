# Provider contracts — draft

A provider exposes capabilities, not a mandatory service. Native identifiers are opaque strings scoped by provider and workspace. Clients discover available tools at runtime; never invent tool names.

## Required P0 operations
Repository: resolve remote to stable native ID; read configuration at a published revision; publish configuration with expected revision; return commit reference.
Tasks: enumerate project candidates with pagination and completeness; read/create project; read/search/create/update native tasks; map native workflow states; append handoff evidence.
Documentation: discover/read/create/update context index and decision documents; preserve revision and visibility where supported.
Design: optional read/link capability.

Each operation returns success with native ID/revision or a typed failure (unavailable, forbidden, not found, ambiguous, conflict, unsupported). Missing access is not absence. Never silently fall back to a different provider.

## Bootstrap
Resolve repository, enumerate verified reverse links, reconcile saved IDs, request approval for new resources, create only missing items, publish bindings, verify both sides. Serialize bootstrap where possible. Recheck before mutation and after uncertain responses. The pure resolver in core/contracts.py handles identity decisions only; it does not implement API calls, locks or transactional guarantees.

## Clients
Cloud uses connected tools; local may use MCP or authenticated CLI. Both must publish the same bindings and read the same native records. Python core is optional for clients that cannot execute it; equivalent behavior must be tested. No credentials in shared config.
