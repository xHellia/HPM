# Hell Project Manager (HPM)

**Different agents. Same project. Shared context.**

An open, agent-agnostic protocol for persistent project context, shared task management and collaboration between cloud and local AI agents.

HPM applies a workflow standard to independent projects. It does not own, register, host or control them. Removing HPM must not make project data inaccessible.

## HPM 0.2

HPM remains an open, AI/platform-independent protocol. Native plugins distribute
the same rules; they do not become the authoritative source or own project data.
Version 0.2 adds [generated agent instructions](docs/customization.md),
[existing-project audit and PR preparation](docs/adoption.md), persisted state
mapping, and an [optional Figma workflow](docs/design.md). Linear is the preferred
shared knowledge and task provider; Notion is not a supported HPM provider.

The controlled private cross-client trial demonstrated a cloud-to-local
implementation handoff, cloud verification, owner acceptance, a reviewed
schema-1 to schema-2 upgrade, and repeated context recovery by local Codex
and cloud ChatGPT. Native IDs, task history and resource counts were preserved;
the Python verification artifact passed in both clients. The owner accepted
the functional results and authorized HPM 0.2.

The trial did not certify a strictly memory-disabled cloud session or automatic
activation of ChatGPT project instructions. Live adoption of an unbound project,
reverse bootstrap, interruption recovery, design-task acceptance and detachment
remain unverified. This release does not waive project-specific read-only audit,
owner approval, branch policy or acceptance requirements. See [roadmap](docs/roadmap.md).

The native account plugin uses the same seven Skills and GitHub/Linear app
bindings. Figma is optional through a separately connected host tool. Native
account packaging does not imply public plugin-directory submission or automatic
activation of project instructions.

## HPM 0.1.0-alpha.1

The first prerelease was published before the controlled cloud/local pilot.
See the HPM 0.2 release status above for current evidence.
This historical release supports schema 1 only and is not a production release.

## What works

- The Python CLI verifies the published `.hpm/project.yaml` binding on the GitHub default branch against native Linear project and context IDs. With explicit approval it can create missing resources and publish a new binding. A retry starts with discovery.
- Linear holds the context index, decisions, tasks and handoff comments. The CLI checks ownership, revision and state mapping before task changes. Closing a task requires explicit acceptance.
- Seven skills cover coordination, connection, context recovery, planning, execution, review and optional design. The standalone ChatGPT skill uses host-provided tools. The local plugin also includes the optional Python CLI.

The first profile uses Linear for tasks and documentation and GitHub for the repository. Local-only operation, other provider profiles and migrations remain planned. Direct CLI publication of an absent binding needs a writable default branch; otherwise prepare for the project's approved PR workflow. Linear changes use read-before-write checks. Run one writer at a time.

## Installation

Download the appropriate archive from the [HPM 0.2 release](https://github.com/xHellia/HPM/releases/tag/v0.2.0).

| Archive | Use |
| --- | --- |
| `hpm-codex.zip` | Local Codex marketplace with the plugin and seven skills |
| `hpm-chatgpt.zip` | Standalone cloud skill with workflow references and templates |
| `hpm-plugin.zip` | Portable plugin directory with root `plugin.json` |
| `hpm-native-chatgpt.zip` | Native ChatGPT account plugin package (requires eligible account and existing app access) |

For Codex, extract `hpm-codex.zip` into a persistent directory and run these commands there.

```sh
codex plugin marketplace add .
codex plugin add hpm@hpm-pilot
codex plugin list --marketplace hpm-pilot
```

For cloud ChatGPT, check whether your workspace supports skill uploads and the required Linear and GitHub operations. Follow the [pilot guide](docs/pilot.md) for installation, access checks and the two-way acceptance run.

## Build and test

Run `python tools/package.py` from the repository root to build the four archives in `dist/`: portable plugin, Codex marketplace, standalone cloud skill and native account-only ChatGPT package. For the CLI and tests, use Python 3.10+ in a virtual environment. The verification workflow runs tests and packaging on Linux and Windows; a passing run is not proof of live provider acceptance.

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
- [Schema 2 project configuration](examples/project-v2.yaml) ([legacy schema 1](examples/project.yaml))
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
