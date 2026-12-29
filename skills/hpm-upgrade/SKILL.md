---
name: hpm-upgrade
description: Perform a targeted HPM update in an existing project or, separately, an explicitly requested instruction audit. Use for "обнови протокол HPM" or "обнови HPM".
---
# Update HPM

For an explicit update, check the requested stable release (latest stable if
unspecified) first and use that tagged release's upgrade.md and compatible
tool/template. The target guide governs the update. Do not first run
hpm-context, hpm-connect, full provider discovery or reconciliation.

HPM 0.4.1 uses the same schema 2/protocol 0.4. Resolve the selected
repository and existing binding. Read only affected instructions and
applicable publication rules. For an ordinary update, never query Linear
or Figma unless an actual blocker, explicit scope or project rule demands
it. Update only HPM-managed sections, necessary version scalar and
unambiguous active version pins. Preserve other project-owned text and
native IDs. Preview and apply with the guarded local CLI or equivalent
cloud patch. The explicit request authorizes the mechanical update subject
to project policy. Do not create tasks, run audits, rebuild apps, run extra
tests or force PR/CI unless the user or applicable project rule requires
them. Reuse a matching update if it exists; stop when already current.
Report changed files, published/local result and pending checks or host
activation. Never upgrade on reconnect.

For an explicitly requested instruction audit or reconciliation, use the
coordinator's references/reconciliation.md instead. Do not combine it with
a routine update.
