# Connect existing projects without re-creating them (HPM 0.5)

Start with a read-only comparative audit and obtain explicit owner approval before adopting an existing project. HPM 0.2 has accepted functional cross-client recovery on an upgraded binding; unbound adoption requires controlled, project-specific verification. Do not assume general production migration readiness.

Run [instruction reconciliation](reconciliation.md) during the audit. For a new
schema-2 binding use 0.5 and an explicit verified mapping. A bound 0.2, 0.3 or 0.4 project
uses the upgrade workflow instead of adoption.

1. Select the existing repository, Linear workspace, team and project by native
   IDs. Review current instructions, access, Git policy, document inventory,
   task history, state mapping and optional design references. Start read-only:

   ```sh
   python -m core --repo owner/example audit-existing --workspace W --team T --project P
   ```

   A name alone is never sufficient. Review the inventory with the owner. Missing
   visibility, an archived or inaccessible project, conflicting links, incomplete
   pagination, or reserved-context conflict stops processing. A standalone link
   to another repository requires explicit reconciliation outside the CLI.

2. After authorization, prepare the association and proposed Git configuration.
   Existing Linear project description is preserved and the HPM marker appended;
   the native project ID, existing issues, comments and documents are retained.
   The CLI creates only an absent HPM Context document. A read-before-write
   check and rediscovery reduce conflicts but cannot guarantee atomicity.

   ```sh
   python -m core --repo owner/example connect --workspace W --team T --adopt-project P --prepare --approve --mapping '{"backlog":"B","ready":"T","in progress":"I","review":"R","done":"D"}'
   ```

   Use actual native state IDs, not the placeholders. Review/blocked are optional;
   never map them to unrelated states. Public repositories additionally require
   `--approve-public` for proposed private identifiers. This command writes to
   Linear after approval but **does not publish to GitHub**. The returned
   `config_yaml` is pending; no claim of a connected project until publication
   and readback. Use the same `--prepare` path for new projects on protected
   branches. Serialize setup and review uncertain responses before retrying.

3. Use the returned YAML and prepare the generated instructions on a project
   branch. Preview the generation first; supply the exact YAML on stdin:

   ```sh
   python -m core instructions --project-dir /path/to/project --binding-stdin --diff
   python -m core instructions --project-dir /path/to/project --binding-stdin --write
   ```

   If configuration already exists and differs, review its migration separately.
   Check that existing instructions and files were not overwritten. Review
   `git diff`, existing CI and domain requirements. Commit and open a PR
   according to project policy. No forced default-branch writes or protection
   bypass. The CLI prepares data; actual PR creation and merge are performed
   through authorized Git/GitHub tools.

4. After merge, reconnect from a fresh client and read the published native
   IDs, context, instructions, state map and task history. Confirm no extra
   project or task was created. Run `python -m core --repo owner/example sync-cloud --write`
   after publication for initial 0.5 setup. Apply the ChatGPT entry point through its host and
   confirm it loads on a new conversation. A pending PR is not a verified binding.

5. Inventory existing knowledge before moving documents into Linear. Use a
   Linear context index pointing to product vision, requirements, decisions,
   research, design and active work. Track actionable ideas in native issues
   instead of a second database. Keep engineering ADR/test/build docs in GitHub.
   Preserve source and links until fidelity (including required history,
   comments and attachments) has been approved. HPM intentionally has no Notion
   provider or automatic Notion migration. If a source cannot be represented
   without material loss, stop and ask the owner; do not delete it.

An existing schema-1 binding can be upgraded to a persisted schema-2 mapping
with `connect --mapping ... --prepare --approve` and reviewed publication.
The stored native project/context IDs are preserved. A published mapping must
not be overridden for a single task. Missing optional states remain unavailable;
record handoff/blocked evidence without an unrelated state transition.

Actual Linear ProjectUpdate permissions for unbound adoption, protected-branch enforcement, knowledge migration fidelity and fresh cloud instruction activation still require project-specific verification.
