# Hell Project Manager (HPM)

**Different agents. Same project. Shared context.**

An open, agent-agnostic protocol for persistent project context, shared task management and collaboration between cloud and local AI agents.

HPM applies a workflow standard to independent projects. It does not own, register, host or control them. Removing HPM must not make project data inaccessible.

## 0.2.0-dev.1 (unreleased)

HPM remains an open, AI/platform-independent protocol. Native plugins distribute
the same rules; they do not become the authoritative source or own project data.
The development branch adds [generated agent instructions](docs/customization.md),
[existing-project audit and PR preparation](docs/adoption.md), persisted state
mapping, and an [optional Figma workflow](docs/design.md). Linear is the preferred
shared knowledge and task provider; Notion is not a supported HPM provider.
These features require a new live pilot before production migration.

The native account plugin is built from the same sources by `python tools/package.py`
as `dist/hpm-native-chatgpt.zip`. This account-only adapter bundles all seven
Skills and the verified GitHub/Linear app bindings. Figma remains opt-in via
the separately connected host tool: account plugin uploads reject optional
app dependencies, so Figma is intentionally not a required app. Its Skills and
reference guide remain packaged. Native account packaging does not imply
public directory submission or runtime invocation verification. The portable
plugin and standalone cloud skill remain independent of these app bindings.

A controlled private pilot demonstrated a cloud-to-local implementation
handoff, cloud verification, owner acceptance, and an existing schema-1 to
schema-2 upgrade through a reviewed PR. The native IDs and resource counts
were preserved on two subsequent cloud readbacks; the generated instructions
were published. An independent fresh local session on the upgraded binding,
reverse bootstrap, activation of cloud project instructions, unbound project
adoption, live interruption recovery and design-task acceptance remain open.
This development branch is not approved for general production migration.

## HPM 0.1.0-alpha.1

The first prerelease was published before the controlled cloud/local pilot.
For current evidence and remaining gates see the 0.2 development status above.
This historical release supports schema 1 only and is not a production release.

## What works

- The Python CLI verifies the published `.hpm/project.yaml` binding on the GitHub default branch against native Linear project and context IDs. With explicit approval it can create missing resources and publish a new binding. A retry starts with discovery.
- Linear holds the context index, decisions, tasks and handoff comments. The CLI checks ownership, revision and state mapping before task changes. Closing a task requires explicit acceptance.
- Seven skills in the development branch cover coordination, connection, context recovery, planning, execution, review and optional design. The standalone ChatGPT skill uses host-provided tools. The local plugin also includes the optional Python CLI.

The first profile uses Linear for tasks and documentation and GitHub for the repository. Local-only operation, other provider profiles and migrations remain planned. GitHub publication needs a writable default branch. Linear changes use read-before-write checks. Run one writer at a time.

## Installation

Download the appropriate archive from the [v0.1.0-alpha.1 prerelease](https://github.com/xHellia/HPM/releases/tag/v0.1.0-alpha.1).

| Archive | Use |
| --- | --- |
| `hpm-codex.zip` | Local Codex marketplace with the plugin and six skills |
| `hpm-chatgpt.zip` | Standalone cloud skill with workflow references and templates |
| `hpm-plugin.zip` | Portable plugin directory with root `plugin.json` |

For Codex, extract `hpm-codex.zip` into a persistent directory and run these commands there.

```sh
codex plugin marketplace add .
codex plugin add hpm@hpm-pilot
codex plugin list --marketplace hpm-pilot
```

For cloud ChatGPT, check whether your workspace supports skill uploads and the required Linear and GitHub operations. Follow the [pilot guide](docs/pilot.md) for installation, access checks and the two-way acceptance run.

## Build and test

Run `python tools/package.py` from the repository root to build the four development archives in `dist/`: portable plugin, Codex marketplace, standalone cloud skill and native account-only ChatGPT package. For the CLI and tests, use Python 3.10+ in a virtual environment. The verification workflow runs tests and packaging on Linux and Windows; a passing run is not proof of live provider acceptance.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m core --help
```

The suite uses synthetic API responses. The [audit](docs/audit.md) describes the checks performed and remaining limitations.

## Documentation

- [Changelog](CHANGELOG.md)
- [Protocol](docs/protocol.md)
- [Roadmap and acceptance tests](docs/roadmap.md)
- [Pilot installation and verification](docs/pilot.md)
- [Provider contracts](docs/providers.md)
- [Example project configuration](examples/project.yaml)
- [Agent instruction generation and customization](docs/customization.md)
- [Existing-project adoption and PR preparation](docs/adoption.md)
- [Optional design workflow](docs/design.md)
- [HPM contributor instructions](AGENTS.md)

## Principles

- One authoritative source per information type; no mandatory duplication.
- Persist approved decisions and task outcomes outside chat history.
- Discover existing projects before creating anything.
- Request missing access explicitly; never store credentials in project files.
- Adapt workflow depth to the task, not the agent or client.
- Prefer deterministic operations and non-destructive migrations.

## License

HPM is licensed under the [MIT License](LICENSE).
