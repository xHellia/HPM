# Hell Project Manager (HPM)

**Different agents. Same project. Shared context.**

An open, agent-agnostic protocol for persistent project context, shared task management and collaboration between cloud and local AI agents.

HPM applies a workflow standard to independent projects. It does not own, register, host or control them. Removing HPM must not make project data inaccessible.

## Status

Early design draft; not yet an installable plugin. ChatGPT and Codex are the initial target clients. Linear and GitHub are the preferred shared providers; local-only operation is a planned alternative.

## Start here

- [Protocol](docs/protocol.md)
- [Roadmap and acceptance tests](docs/roadmap.md)
- [Example project configuration](examples/project.yaml)
- [Agent instructions](AGENTS.md)

## Principles

- One authoritative source per information type; no mandatory duplication.
- Persist approved decisions and task outcomes outside chat history.
- Discover existing projects before creating anything.
- Request missing access explicitly; never store credentials in project files.
- Adapt workflow depth to the task, not the agent or client.
- Prefer deterministic operations and non-destructive migrations.

## License

License selection is pending maintainer approval. Public visibility alone does not grant an open-source license.
