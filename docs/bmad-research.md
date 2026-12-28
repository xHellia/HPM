# BMAD research and adoption

Reviewed 2026-12-27, upstream main (not pinned to a release).
Sources: [license](https://github.com/bmad-code-org/BMAD-METHOD/blob/main/LICENSE), [coordinator](https://github.com/bmad-code-org/BMAD-METHOD/blob/main/skills/core-tools/bmad/SKILL.md), [customization](https://github.com/bmad-code-org/BMAD-METHOD/blob/main/skills/core-tools/bmad-customize/SKILL.md), [developer](https://github.com/bmad-code-org/BMAD-METHOD/blob/main/skills/method/bmad-agent-dev/SKILL.md), [ticket rules](https://github.com/bmad-code-org/BMAD-METHOD/blob/main/tools/ticket-tree-rules.md), [architecture skill](https://github.com/bmad-code-org/bmad-plugins/blob/main/plugins/method/skills/bmad-architecture/SKILL.md).

Upstream uses MIT with copyright BMad Code, LLC and separate trademark notice. HPM implements independently worded workflows inspired by these mechanisms; no upstream source files or scripts are vendored. If code is copied later, preserve required notices and record exact revision. The maintainer subsequently approved the [MIT license](../LICENSE) for HPM.

## Adoption
- Coordinator dispatches by intent and actual capabilities, not fixed personas.
- Small skill entrypoints load targeted references rather than all instructions.
- Native task is the durable specification; no duplicate local ticket tree for Linear.
- Plan near-term work in detail and defer distant breakdown.
- Record architecture invariants and rationale, not a stale mirror of code.
- Separate shared overrides from personal settings and installed defaults.
- Separate implementation evidence from acceptance; require authorized closure.
- Deterministic validation and migration are preferred; scripts and runtime adapters remain future implementation.

Do not adopt mandatory Python/Node runtimes, duplicated ticket synchronization or a BMAD installation dependency. Research is selective, not a full audit of upstream runtime.

## Role and routing review — 2026-12-28

Reviewed upstream [v7.3.0](https://github.com/bmad-code-org/BMAD-METHOD/tree/v7.3.0),
its MIT license, [agents](https://docs.bmad-method.org/agents/agents/),
and [ticket tree](https://docs.bmad-method.org/plan/set-up-the-ticket-tree/).
HPM adopts the six functional role names (with upstream names as optional aliases)
and the intent-first, selective reference loading pattern. HPM implements its
own role instructions. BMAD's local Markdown ticket tree and optional tracker
mirroring are adapted to Linear as the authoritative task and knowledge
provider, enabling cross-client recovery without synchronization overhead.
No upstream prompts or implementation are copied.
