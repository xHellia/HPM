# Hell Project Manager (HPM)

**Different agents. Same project. Shared context.**

HPM is an open protocol for working on the same project across cloud ChatGPT,
local Codex and other compatible clients. Each client recovers the current task,
decisions and handoff from the project's own tools. No central HPM database is
required.

[Download HPM 0.4.1](https://github.com/xHellia/HPM/releases/latest) · [Protocol](docs/protocol.md) · [Upgrade guide](docs/upgrade.md)

## Where project information lives

| Source | Responsibility |
| --- | --- |
| GitHub | Code, architecture, engineering documentation, tests, CI and the published project configuration |
| Linear | Project context, requirements, decisions, tasks, acceptance and handoffs |
| Figma (optional) | Design files, components and visual references through an authorized host connector |

The project keeps its native IDs and access controls. HPM uses the existing
GitHub and Linear connections. The optional Figma workflow needs separate
access. The Python CLI has no built-in Figma adapter.

## Install

Choose a package from the [latest release](https://github.com/xHellia/HPM/releases/latest).

| Archive | Use |
| --- | --- |
| `hpm-codex.zip` | Local Codex marketplace including the plugin, eight skills and Python CLI |
| `hpm-native-chatgpt.zip` | Native plugin package for eligible ChatGPT accounts |
| `hpm-chatgpt.zip` | Standalone cloud skill with the workflows and references |
| `hpm-plugin.zip` | Portable plugin with a root manifest and local CLI |

For Codex, extract the marketplace archive into a persistent directory and run
the following commands there. Keep the catalog ID for compatibility.

```sh
codex plugin marketplace add .
codex plugin add hpm@hpm-pilot
codex plugin list --marketplace hpm-pilot
```

For ChatGPT, install the supported package and connect GitHub and Linear.
Apply the generated cloud instructions through the project's settings where
supported. Verify the result in a new chat. Plugin installation alone does
not activate project instructions. See [client setup and verification](docs/pilot.md).

## Start working

- **Connect a project.** Give the agent the repository URL. It checks for an
  existing binding and verifies the project by native IDs. For an existing
  unbound project, start with a [read-only audit](docs/adoption.md).
- **Resume work.** Ask the agent to recover the project context and next step.
  It restores missing identity and task context, reading only relevant records.
- **Hand off a task.** Record actual changes, checks, unresolved issues and
  the next step in Linear. Distinguish local work from published changes.
  Mark work Done after owner acceptance.
- **Update HPM.** Ask “Update the HPM protocol” or “Обнови протокол HPM”.
  The agent resolves the target release and changes only affected HPM entry
  files and necessary version pins. Same-protocol patches leave the binding
  unchanged; no routine Linear/Figma access or audit. Follow actual project
  publication requirements. See [upgrades](docs/upgrade.md).

## Context on demand and roles

Discuss a screenshot, brainstorm or ask a question without automatically
querying project providers. When live project work needs more information,
read the appropriate Linear task/document, relevant repository files or
Figma node. Reuse already verified session context. Revalidate affected
resources before writes; recover full context for connection, missing identity,
conflicts. Instruction updates have their own targeted workflow.

HPM routes by intent to six optional roles based on BMAD: Business Analyst
(Mary), Product Manager (John), Product Owner (Sofia), UX Designer (Sally),
System Architect (Winston) and Developer (Amelia). Ask for a role directly
or let the coordinator select it. The same client can switch roles without
additional agent calls. Owner acceptance and native project policy still apply.
See [context routing and roles](docs/routing.md).

## Project files

| File | Purpose |
| --- | --- |
| [`.hpm/project.yaml`](examples/project-v2.yaml) | Protocol version, providers, native IDs and workflow states |
| `.hpm/rules.md` | Project-specific constraints and pointers to authoritative rules |
| `AGENTS.md` | Local instructions with a checksum-protected HPM section |
| `.hpm/chatgpt.md` | Generated cloud entry point |

The [instruction generator](docs/customization.md) preserves text outside its
managed sections. The [reconciliation review](docs/reconciliation.md) distinguishes
redundancy from stricter project rules. Project-owned text stays in place until
its proposed consolidation is approved. Keep credentials out of project files.

## Build and verify

Use Python 3.10+ in a virtual environment from the source root.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m core --help
python tools/package.py
```

The build produces four archives in `dist/`. The CI matrix runs automated
tests and packaging on Linux and Windows. Provider tests use simulated data.
Verify live client permissions, host activation and project-specific behavior
separately. Coordinate one writer across clients. Local writes across multiple
files and cross-service updates are not atomic.

## Further reading

[Provider contracts](docs/providers.md) · [Design workflow](docs/design.md) ·
[Roadmap and verification scope](docs/roadmap.md) · [Changelog](CHANGELOG.md) ·
[Contributor instructions](AGENTS.md) · [MIT license](LICENSE)
