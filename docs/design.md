# Optional local design workflow

For HPM cloud work discuss supplied visual material; native technical/design work belongs to the local client. Figma is a native optional design service, not a mandatory HPM dependency.
The current Python binding still has `providers.design: none`; no Figma API
adapter or automatic Figma file validation is implemented. A project may opt
into the connector-driven design workflow in `.hpm/rules.md`, naming its
authoritative Figma files and existing design acceptance rules.

- For discussion of supplied designs, use the conversation and supplied artifacts.
  Fetch native context only when needed under [routing](routing.md).
- Use native Figma tools to establish access to the intended file and node.
  A title, screenshot or unverified URL does not establish identity or authority.
- Store approved UX requirements and decision rationale in Linear. Link the
  exact Figma file/node in the task; keep the design artifacts in Figma and code
  in GitHub. Never copy design artifacts or confidential links unnecessarily.
- Distinguish experimental playgrounds from approved design-system components.
  Preserve component, variable, style and instance relationships when the
  project's specifications require them. Do not promote a proposed design
  or claim a visual match without the required review.
- Review the actual node and implementation evidence against approved criteria.
  Record visual acceptance, discrepancies, tests and next action in the task.
  If Figma access or approval is missing, stop the design operation and report it.

This is procedural integration using existing Figma tools. A live design-task
pilot and richer machine-readable design bindings remain open.
