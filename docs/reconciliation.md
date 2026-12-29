# Instruction reconciliation (explicit audit)


Run this review for existing-project adoption and explicitly requested instruction
audits. A routine HPM update does not trigger this review. Compare the target protocol and generated entry point against all
applicable project-owned text, including unmanaged AGENTS.md sections, rules,
bootstrap, engineering governance, nested agent files, local overrides and
linked build, security, design and acceptance instructions. Follow relevant
links once per revision. Note cycles and missing references. Do not treat
the two generated client copies as duplication. Never publish private local
content or credentials in the review.

For each rule or group with identical scope, record source path/section,
meaning, authoritative destination, classification and proposed disposition
in the review or PR. Compare requirements, exceptions, scope and enforcement,
including equivalent wording in different languages. Use these five classes:

| Class | Disposition |
| --- | --- |
| Covered by HPM | Cite the exact target rule. Propose replacing the redundant text with a pointer. |
| Partial overlap | Keep stricter requirements, exceptions and project-specific details at their authoritative source. Link the shared part. |
| Project-specific | Preserve, including safety, architecture, ADRs, approvals, protected branches, CI, design and local-only setup. |
| Conflict | Describe both requirements and effects. Preserve both and stop the affected change for owner resolution. |
| Obsolete | Provide evidence and propose retirement. Preserve until approved. |

The agent must perform semantic review even when the CLI reports no matches.
Keep uncertain rules and flag them. Prefer one source per rule and short
pointers from .hpm/rules.md. Preserve every required entry point. Do not
discard a bootstrap file solely because it links back to AGENTS.md.
Include specific replacement text or a suggested diff for each proposed consolidation, with a pointer to the retained rule. After approval of the proposed consolidation, edit only authorized passages
outside managed blocks, verify the destination and inbound links, and include
the changes in the same project PR when possible. A generic update request
permits preparing the protocol diff and proposing consolidation. It does not
authorize deleting project-owned rules, relaxing constraints or bypassing
project review. Keep unresolved cleanup explicit.


Review generic instructions that demand provider reads on every conversation,
full task inventories, or loading unrelated documents. Propose intent-based
wording using routing.md while preserving explicit project-specific checks.

The offline inventory command lists repeated lines, topic hints and version
pins in conventional instruction files and extra selected sources. It makes
no semantic verdict.

    python -m core reconcile --project-dir PATH --source docs/OTHER.md

Review only the requested scope and preserve project-owned rules until the
owner approves their consolidation. An ordinary upgrade does not run this
command or require the audit report.
