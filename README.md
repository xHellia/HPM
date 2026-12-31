# Hell Project Manager (HPM)

**Different agents. Same project. Shared context.**

HPM is an open protocol for cloud product planning and local implementation
using independent projects' existing tools. It has no central registry or
server.

[Download HPM 0.5.2](https://github.com/xHellia/HPM/releases/latest) · [Protocol](docs/protocol.md) · [Update](docs/upgrade.md)

## Shared workflow

| Client | Responsibility |
| --- | --- |
| Cloud ChatGPT | Discuss ideas, requirements, decisions, tasks and reported results through Linear. No GitHub calls. |
| Local Codex | Implement and verify tasks, manage code and publication, use optional project integrations; hand off through Linear. |

Discuss supplied material directly. Read only needed records for current facts
or authorized changes. Technical reports and acceptance are distinct. Roles
are optional and loaded when useful. Native IDs, permissions and owner decisions
remain with the project.

## Install

Choose an archive from the latest release.

| Archive | Use |
| --- | --- |
| hpm-codex.zip | Local Codex marketplace with technical workflows and CLI |
| hpm-plugin.zip | Portable local plugin and CLI |
| hpm-native-chatgpt.zip | Native cloud plugin with Linear only |
| hpm-chatgpt.zip | Standalone Linear-only cloud skill |

For Codex extract the marketplace archive into a persistent directory:

    codex plugin marketplace add .
    codex plugin add hpm@hpm-pilot
    codex plugin list --marketplace hpm-pilot

For ChatGPT install the cloud skill/plugin and connect Linear. After local
setup or update, apply the generated cloud entry point through supported
project settings. A persistent context link/ID is the practical binding:

    В проекте используется протокол HPM
    HPM Context: <Linear document link or ID>

Prefer the document URL if you use multiple Linear connections. Choose
the intended connection when ambiguous. Six optional role guides load
on demand within each client's access boundaries.

Actual host invocation and automatic identity from a single generic phrase
remain to be verified in use. No need to give the link in each chat.

## Work

- Local Codex connects/adopts the project, verifies native bindings and
  publishes the generated instructions and existing Linear context projection.
- Cloud ChatGPT plans work directly in Linear; bounded task search precedes
  authorized task creation. Local Codex implements and leaves HPM handoff.
- Both use the latest relevant task and handoff. Cloud never opens repository
  evidence. Owner acceptance is required for Done.
- To update HPM, request the local client to follow the stable release guide.
  No ordinary upgrade triggers an audit or extra CI/build. Synchronize the
  existing cloud binding once for the 0.5 migration.

For a known task use `task ID --latest`. Use `context --brief` to see the
index and up to five recently updated active tasks. The unqualified
`context` command requests a full inventory. See [CLI routing](docs/routing.md).

## One Linear entry point

Use **HPM Context** for the project's protocol version and client guidance.
The local binding supplies the version. Topic documents link back to this
index and keep their own rules. Preserve historical versions in decisions
and task history. Use the [explicit document audit](docs/upgrade.md#linear-document-review)
only when requested. Routine updates never scan Linear documents.

## Project files and context

| Resource | Purpose |
| --- | --- |
| .hpm/project.yaml | Schema 2, protocol and native binding |
| .hpm/rules.md | Project-specific engineering and safety constraints |
| AGENTS.md | Local entry point |
| .hpm/chatgpt.md | Short cloud entry point with native context pointer |
| Linear HPM Context | Cloud-readable binding, product rules and work links |

The generator preserves user text outside managed sections. Use the
[upgrade guide](docs/upgrade.md), [cloud workflow](docs/cloud-linear.md),
[adoption](docs/adoption.md) and [explicit reconciliation](docs/reconciliation.md).
Keep project credentials out of shared content.

## Build

    python -m pip install -r requirements.txt
    python -m unittest discover -s tests
    python tools/package.py

The standard automated suite and four archives verify packaged behavior;
live host behavior and permissions require actual project work. See
[roadmap](docs/roadmap.md), [changelog](CHANGELOG.md) and [license](LICENSE).
