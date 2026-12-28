# HPM cross-client verification guide (0.1, 0.2 and 0.3)

For the current release use [the upgrade guide](upgrade.md). The original 0.1 commands below remain applicable to schema-1 bindings. For
0.2 migration, generated instructions, persisted states and native packaging,
use the schema 2 section at the end of this document.

Use a fresh private GitHub repository with an initial commit and a disposable Linear workspace and team. Verify both clients have access to the same resources. Keep the pilot free of production data. Run one writer at a time.

## Build and install

Run `python tools/package.py` in the HPM source directory. The archives in `dist/` use an explicit file list. The portable plugin has a root manifest and eight skills. The local catalog includes the same plugin and a marketplace entry. The standalone cloud skill bundles the shared workflows, templates and provider rules without the Python CLI.

### Local Codex

Extract `hpm-codex.zip` into a dedicated, persistent directory. From that directory run

```sh
codex plugin marketplace add .
codex plugin add hpm@hpm-pilot
codex plugin list --marketplace hpm-pilot
```

Check the installed and enabled flags. Open a new session and select HPM. The catalog is a local source. Keep it available for refresh. The portable `hpm-plugin.zip` is for hosts accepting a plugin directory with root `plugin.json`. Extract it for that workflow.

The optional CLI needs Python 3.10+ and PyYAML. Use a separate virtual environment. Run the following from `plugins/hpm/skills/hpm/scripts` in the extracted catalog, or from the HPM source root.

```sh
python -m pip install -r requirements.txt
python -m core --help
```

Provide `GITHUB_TOKEN` and `LINEAR_API_KEY` through the local process environment. Use a GitHub token scoped to the disposable repository with metadata and contents access, and a Linear key with the required workspace and team access. Check write permissions separately. Keep keys out of the repository, command arguments, chat and pilot evidence. The CLI only uses github.com and Linear's public GraphQL endpoint. When running from the scripts directory always pass `--repo`. Without it the CLI resolves the current Git origin.

### Cloud ChatGPT

In an eligible workspace open Plugins → Skills → Add → Upload from your computer. Use `hpm-chatgpt.zip` for a host accepting a skill archive or the extracted `hpm/` directory if supported. If the surface only offers an editor, import the instructions and supporting references through the supported editor workflow. Verify that all referenced files are readable. Check the scan result and workspace permissions. Connect Linear and GitHub separately, verify the workspace and scope, then open a new chat. Ask HPM to inspect a named disposable repository in read-only mode. Confirm the actual operations and pagination available in that session.

A local marketplace installation does not establish cloud availability. A workspace administrator can use the supported plugin publishing flow where available. A skill does not grant permissions or supply connector actions. If the host cannot prove absence, read the required IDs or perform a requested write, stop at the missing capability. The local client can perform the approved bootstrap when cloud creation is unavailable.

## Local commands

Replace the example identifiers with disposable resources. Start with verification. The second command creates missing resources and publishes a new binding on the default branch. Only use it after confirming the exact scope and publication. For a public repository it also requires `--approve-public`.

```sh
python -m core --repo owner/example connect
python -m core --repo owner/example connect --workspace WORKSPACE_ID --team TEAM_ID --name "Example" --approve
python -m core --repo owner/example context
python -m core --repo owner/example states
python -m core --repo owner/example document DOCUMENT_ID
python -m core --repo owner/example task ISSUE_ID
```

Use `context` to retrieve the index, document references and active project issues. Use `task` to read the task and handoffs newest first. For writes, supply the entire Markdown body on stdin for `plan` and `decision`. For updates, use the current revision from the native record. A decision update replaces the full text. Preserve the existing content and verify the diff before approving.

```sh
python -m core --repo owner/example plan "Pilot feature" --write
python -m core --repo owner/example decision "Pilot decision" --write
python -m core --repo owner/example transition ISSUE_ID "in progress" --revision REVISION --write
python -m core --repo owner/example handoff ISSUE_ID --revision REVISION --write
python -m core --repo owner/example transition ISSUE_ID review --revision NEW_REVISION --write
```

For `handoff` pass one JSON object on stdin with nonempty strings for `changes`, `tests`, `unrun`, `published`, `unpublished`, `blockers`, `next_action` and `acceptance`. Use explicit values such as "None" where appropriate. Re-read the issue after commenting. A transition to done additionally requires `--accepted` after checking all criteria.

For legacy schema 1 teams with different state names pass `--mapping` to plan and transition as a JSON object mapping all six logical names to distinct active native IDs. Agree on the mapping across clients. Stop on unknown or ambiguous states. Schema 2 persists an explicit mapping. Never store credentials in project files. The `states` command returns each ID with its name and a terminal flag for completed states.

## Acceptance run

1. Start with cloud ChatGPT in a new disposable project. Request discovery, verify capabilities and approve bootstrap only if all requirements are met. Capture the commit and IDs. In a fresh local session verify the same binding and read a decision and task.
2. Repeat with local Codex first in a second disposable project. Read the published configuration with cloud ChatGPT. Compare native IDs and revision. Perform two read-only reconnects and compare resource counts.
3. In one client record a task, evidence and the next action. In the other client read the latest handoff and verify the referenced GitHub commit. Check that unpublished work is explicitly identified. Verify a stale revision or another assignee stops a transition.
4. Exercise missing access and interrupted recovery in a disposable environment. Verify no extra projects, context documents or configuration commits. Record the actual outcome of each step, including skipped steps.
5. Remove the local installation with `codex plugin remove hpm@hpm-pilot`. Remove the standalone skill through its host. Verify the native data remains accessible directly. Keep any record of the pilot outside HPM source control.

## Sources

- [OpenAI plugin packaging and local marketplaces](https://developers.openai.com/plugins/build/plugins)
- [OpenAI skill structure](https://developers.openai.com/plugins/build/skills)
- [ChatGPT skill availability, upload and review](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)
- [Workspace skill controls](https://learn.chatgpt.com/docs/enterprise/skills)
- [Linear authentication and errors](https://linear.app/developers/graphql)
- [Linear pagination](https://linear.app/developers/pagination)
- [Linear SDK schema](https://github.com/linear/linear/blob/master/packages/sdk/src/schema.graphql)
- [GitHub repository metadata](https://docs.github.com/en/rest/repos/repos#get-a-repository)
- [GitHub contents API](https://docs.github.com/en/rest/repos/contents#create-or-update-file-contents)

## Schema 2 and current packaging

Build all four archives with `python tools/package.py`. The native account
plugin includes the same eight skills and account-specific app bindings; the
portable and standalone distributions remain independent. Installing a plugin
is not automatic activation of project instructions.

For an existing schema-1 sandbox, verify the published binding and native
state IDs first, review a schema-2 mapping, and run `connect --prepare --approve
--mapping ...` with actual IDs. Prepare and publish the proposed YAML and
generated entry points together through the project's approved PR workflow.
See [adoption](adoption.md) and [customization](customization.md). Review and
blocked may be omitted if unavailable. Re-read the post-merge configuration,
check context IDs and resource counts, and verify fresh client recovery.

A controlled private trial exercised this upgrade, preserved native records,
and recovered the upgraded binding in both fresh local and new cloud sessions.
Both clients verified the artifact and instructions; the local CLI preview
reported zero changes. Owner acceptance was recorded. Strict cloud memory
isolation and application of the cloud entry point through host settings were
not certified. Unbound adoption, reverse bootstrap, live interrupted writes,
design-task verification and detachment remain open. See [the roadmap](roadmap.md)
and require project-specific audit and acceptance before migration.
