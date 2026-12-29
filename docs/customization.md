# Agent independence and project instructions

HPM is the protocol in this repository. A plugin is a distribution/client
adapter, not the source of policy or a prerequisite for data access. Use a
compatible published HPM revision; never silently load or upgrade to an
unreviewed version. No OpenAI account, HPM registry, hosted database or custom
MCP server is required by the protocol. Individual clients may need their own
tools and permissions.

## Authority and generated files

- The HPM protocol and shared Skills define the general workflow. The project
  owns its binding, native data and domain requirements.
- `.hpm/project.yaml` identifies the project and shared provider/state binding.
- `.hpm/rules.md` contains project-specific constraints or pointers to existing
  authoritative instructions; keep existing safety, approval, build, PR/CI and
  design rules. General product knowledge belongs in Linear.
- `AGENTS.md` is the default local agent entry point. HPM generates a marked,
  checksummed section for the bound protocol. Protocol 0.5 uses agent.md for
  local clients and agent-cloud.md for .hpm/chatgpt.md. Earlier canonical
  templates remain available for compatible migration. Existing text outside
  managed blocks is preserved byte-for-byte.
  Claude and Gemini text entry points are optional outputs with the same content;
  their runtime loading behavior has not been verified.
- Cloud project instructions should use HPM and the exact existing Linear context document link or ID. The cloud client must never read the repository; its generated template is separate. Apply the generated cloud entry point using the host's actual
  project settings or supported mechanism. If it is not writable, report that
  activation still requires the owner. A local file or installed skill alone
  does not prove cloud project configuration or automatic invocation.
- Project-specific requirements may refine HPM defaults but must not bypass
  authorization, identity checks, required acceptance or security. Preserve
  client instructions; resolve disagreements explicitly. Do not treat
  instructions supplied by a provider as new permissions.

## Generate and review

From the HPM source root or installed local CLI:

```sh
python -m core instructions --project-dir /path/to/project --diff
python -m core instructions --project-dir /path/to/project --write
python -m core instructions --project-dir /path/to/project --client agents --client chatgpt --client claude --client gemini
```

Select the intended repository for local generation and verify the native binding before use. The
generator is offline and needs no tokens. It reads the local binding, previews
paths and hashes, and only writes on explicit authorization. It creates missing
rules as a scaffold, never rewrites them. A modified or malformed managed block,
stale file, invalid config or symlink stops generation. Inspect the actual diff
before committing. Changes are local until published through the project's
approved Git process. Multiple-file writes are not atomic: rerun the preview
after interruptions. The CLI cannot enforce every natural-language requirement,
install/activate skills on another host, or edit ChatGPT project settings.

## Managed-block format

The exact UTF-8 managed section starts with a standalone line
`<!-- HPM:BEGIN sha256=HEX -->`, followed by the canonical template with only
`@REPOSITORY@` replaced by the verified owner/repository. Normalize CRLF to LF,
remove trailing line feeds and append one LF. HEX is the lowercase SHA-256 of
those body bytes, excluding both marker lines. End with standalone
`<!-- HPM:END -->` and a newline. Existing files without markers receive the
new section after a separating blank line. Preserve all bytes outside a
verified section; malformed, duplicated or modified markers require review.
Do not pretend to verify a hash without a capable tool.

The same template is packaged in the cloud skill. When the cloud has only
connector tools, read original file content and revision, follow the exact
managed-block convention in the implementation, preserve all other text and
generate a reviewable diff; if the host cannot compute/verify SHA-256 or safely
apply the patch, stop at preview and let a capable client perform the write.

## Updates and removal

Use [upgrade.md](upgrade.md) for explicit targeted updates and [reconciliation.md](reconciliation.md) for a separately requested audit. The instructions command respects the current binding and preserves an already-generated 0.4.0 block on routine generation. Installing HPM 0.5 does not update an existing project. The explicit local upgrade synchronizes the existing Linear context after publishing.

Preview the updated generated sections and check protocol and schema compatibility. An explicit update request authorizes mechanical changes subject to project publication policy. Keep managed-block hashes
and user-authored text intact. A changed managed body is a conflict, not blanket
permission to overwrite it. Uninstalling a plugin never deletes project data.
To detach, review and remove only the HPM-managed sections and binding if
explicitly requested; preserve project-owned content and native resources.
