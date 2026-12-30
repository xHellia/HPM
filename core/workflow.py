"""Orchestrate native reads and writes without a local registry or recovery journal."""
from dataclasses import dataclass, replace

from .cloud import update_context
from .contracts import ProjectRef, State, resolve, repository_urls
from .model import (Binding, CollaborationProvider, Failure, HPMError, RepositoryProvider,
                    identifier, project_name, repository_name, require, STATES, validate_mapping)

CONTEXT = "HPM Context"


def context_link(repository_id, ref):
    return f"HPM GitHub repository ID {repository_id} / Linear project ID {ref.project}"


@dataclass(frozen=True)
class Connection:
    binding: Binding
    revision: str
    commit: str | None
    actor: str


@dataclass(frozen=True)
class PreparedConnection:
    binding: Binding
    revision: str
    actor: str
    publication_pending: bool = True

    @property
    def config(self):
        return self.binding.dump()


class Workflow:
    def __init__(self, repository: RepositoryProvider, collaboration: CollaborationProvider):
        self.repository = repository
        self.linear = collaboration

    def _discover(self, repo, workspace, team, saved=None, adopting=None):
        candidates = self.linear.projects(workspace, team)
        url = f"https://github.com/{repo.name}"
        for candidate in candidates:
            if candidate.repository_urls:
                same_url = any(item.casefold() == url.casefold() for item in candidate.repository_urls)
                require(same_url == (candidate.repository_id == repo.id)
                        or (same_url and candidate.ref == adopting and candidate.repository_id is None),
                        "Linear repository URL and native ID disagree")
        result = resolve(repo.id, candidates, saved)
        if result.state not in (State.MATCH, State.MISSING):
            raise HPMError(Failure(result.state.value), "Resolve project identity before continuing")
        return next((candidate for candidate in candidates if candidate.ref == result.ref), None)

    def _adoption(self, repo, workspace, team, project):
        ref = ProjectRef("linear", workspace, identifier(project))
        match = self._discover(repo, workspace, team, adopting=ref)
        require(match is None or match.ref == ref, "Repository already bound elsewhere")
        selected = [candidate for candidate in self.linear.projects(workspace, team) if candidate.ref == ref]
        require(len(selected) == 1 and selected[0].eligible, "Existing project not eligible", Failure.NOT_FOUND)
        candidate = selected[0]
        require(candidate.repository_id in (None, repo.id), "Project already bound to another repository")
        require(candidate.repository_id is not None or match is None, "Project link changed during discovery")
        marker = context_link(repo.id, ref)
        url = f"https://github.com/{repo.name}"
        require(candidate.repository_id is not None or all(link.casefold() == url.casefold()
                for link in candidate.repository_urls), "Existing repository link requires manual resolution")
        docs = self.linear.documents(ref.project)
        contexts = [doc for doc in docs if doc.title.casefold() == CONTEXT.casefold()
                    or marker in doc.content.splitlines()]
        require(len(contexts) <= 1, "Multiple context documents", Failure.AMBIGUOUS)
        if contexts:
            context = contexts[0]
            require(context.project_id == ref.project and context.content.splitlines()[:1] == [marker]
                    and url in repository_urls(context.content), "Existing context conflicts")
        return candidate, docs

    def audit_existing(self, repository, workspace, team, project):
        repo = self.repository.read(repository_name(repository))
        require(repo.config is None, "Published binding exists; use reconnect/upgrade")
        self.linear.access(identifier(workspace), identifier(team))
        candidate, docs = self._adoption(repo, workspace, team, project)
        return {"repository": repo.name, "repository_id": repo.id, "revision": repo.revision,
                "project": candidate, "documents": [{"id": d.id, "title": d.title} for d in docs],
                "task_count": len(self.linear.tasks(candidate.ref.project)),
                "states": self.linear.states(team), "read_only": True}

    def connect(self, repository, workspace=None, team=None, *, name=None, approved=False,
                public_approved=False, mapping=None, prepare=False, adopt_project=None):
        repo = self.repository.read(repository_name(repository))
        saved = Binding.load(repo.config) if repo.config is not None else None
        if saved:
            require(adopt_project is None or adopt_project == saved.project_id,
                    "Selected project conflicts with published binding")
            require(saved.repository_id == repo.id and saved.repository.casefold() == repo.name.casefold(),
                    "Repository identity changed")
            require(workspace in (None, saved.workspace_id) and team in (None, saved.team_id)
                    and name in (None, saved.name), "Selection conflicts with published configuration")
            workspace, team = saved.workspace_id, saved.team_id
        require(workspace and team, "Select a Linear workspace and team", Failure.APPROVAL)
        actor = self.linear.access(identifier(workspace), identifier(team))
        require(saved is not None or mapping is not None,
                "Supply --mapping before creating a schema-2 project", Failure.INVALID)
        if mapping is not None:
            mapping = self._mapping(team, mapping)
            if saved and mapping != saved.workflow_states:
                require(prepare and approved, "Review a binding update using --prepare --approve",
                        Failure.APPROVAL)
                require(repo.private or public_approved, "Approve public disclosure of workflow IDs",
                        Failure.APPROVAL)
        if adopt_project and not saved:
            require(prepare and approved, "Audit existing project, then authorize adoption via --prepare --approve",
                    Failure.APPROVAL)
            selected, _ = self._adoption(repo, workspace, team, adopt_project)
            require(not name or name == selected.name, "Selected project name differs")
            match = selected
        else:
            match = self._discover(repo, workspace, team, saved.ref if saved else None)
        url = f"https://github.com/{repo.name}"
        if not saved:
            require(approved is True, "Approve bootstrap for this repository and Linear team", Failure.APPROVAL)
            require(repo.private is True or public_approved is True, "Approve public disclosure of Linear identifiers",
                    Failure.APPROVAL)
            require(repo.writable, "GitHub write access required", Failure.FORBIDDEN)
            require(self.repository.read(repository) == repo, "Repository changed during discovery")
            if adopt_project and match.repository_id is None:
                ref = self.linear.adopt_project(workspace, team, repo, match)
                match = self._discover(repo, workspace, team, ref)
            if match is None:
                require(name and name.strip(), "Select a project name", Failure.APPROVAL)
                ref = self.linear.create_project(workspace, team, repo, project_name(name))
                match = self._discover(repo, workspace, team, ref)
            require(not name or name == match.name, "Project name changed during discovery")
            project_name(match.name)
        ref = match.ref
        require(ref.workspace == workspace and ref.provider == "linear", "Unexpected project scope")
        marker = context_link(repo.id, ref)
        documents = self.linear.documents(ref.project)
        contexts = [doc for doc in documents if doc.title.casefold() == CONTEXT.casefold()
                    or marker in doc.content.splitlines()]
        require(len(contexts) <= 1, "Multiple context documents", Failure.AMBIGUOUS)
        if not contexts:
            require(not saved, "Published context document is missing")
            content = (f"{marker}\n\n{url}\n\n"
                       "## Objective\n\n## Instructions and decisions\n\n## Active work and blockers")
            contexts = [self.linear.create_document(ref.project, CONTEXT, content)]
        context = contexts[0]
        require(context.project_id == ref.project and context.content.splitlines()[:1] == [marker]
                and url in repository_urls(context.content),
                "Context backlink mismatch")
        if saved:
            require(context.id == saved.context_document_id, "Context identifier mismatch")
            if mapping is not None and mapping != saved.workflow_states:
                version = saved.protocol_version if saved.workflow_states else "0.5"
                updated = replace(saved, workflow_states=mapping, protocol_version=version)
                return PreparedConnection(updated, repo.revision, actor)
            return Connection(saved, repo.revision, None, actor)
        binding = Binding(match.name, workspace, team, ref.project, context.id, repo.name, repo.id, mapping)
        require(self._discover(repo, workspace, team, ref) == match, "Project link changed during bootstrap")
        require(context in self.linear.documents(ref.project), "Context changed before publication")
        if prepare:
            require(self.repository.read(repository) == repo, "Repository changed before preparation")
            return PreparedConnection(binding, repo.revision, actor)
        commit = self.repository.publish(repo, binding.dump())
        verified = self.connect(repository, workspace, team)
        require(verified.binding == binding, "Published binding differs")
        return Connection(binding, verified.revision, commit, verified.actor)

    def bound(self, repository):
        """Resolve a published binding directly. Discovery stays in connect()."""
        repo = self.repository.read(repository_name(repository))
        require(repo.config is not None, "Publish the project binding first", Failure.NOT_FOUND)
        binding = Binding.load(repo.config)
        require(binding.repository_id == repo.id and binding.repository.casefold() == repo.name.casefold(),
                "Repository identity changed")
        actor = self.linear.access(binding.workspace_id, binding.team_id)
        candidate = self.linear.project(binding.workspace_id, binding.team_id, binding.project_id)
        require(candidate.ref == binding.ref and candidate.eligible and candidate.repository_id == repo.id
                and f"https://github.com/{repo.name}" in candidate.repository_urls, "Project backlink mismatch")
        doc = self.linear.document(binding.project_id, binding.context_document_id)
        require(doc.title.casefold() == CONTEXT.casefold()
                and doc.content.splitlines()[:1] == [context_link(repo.id, binding.ref)]
                and f"https://github.com/{repo.name}" in repository_urls(doc.content),
                "Context backlink mismatch")
        return repo, Connection(binding, repo.revision, None, actor), doc

    def sync_cloud(self, repository, *, write=False):
        """Explicit local publication of the minimal Linear context pointer."""
        repo, connection, doc = self.bound(repository)
        binding = connection.binding
        content = update_context(doc.content, binding)
        changed = content != doc.content
        if changed:
            self._mapping(binding.team_id, binding.workflow_states)
        if changed and write:
            require(self.repository.read(repository) == repo, "Repository changed before context update")
            updated = self.linear.update_document(doc, content)
            require(updated.project_id == doc.project_id and updated.id == doc.id
                    and updated.content == content, "Context update not confirmed")
        return {"context_document_id": doc.id, "project_id": binding.project_id,
                "changed": changed, "applied": changed and write,
                "cloud_context_ready": not changed or write,
                "project_instruction": f"В проекте используется протокол HPM\nHPM Context: {doc.id}"}

    def context(self, repository, *, brief=False):
        if brief:
            _, connection, index = self.bound(repository)
            binding = connection.binding
            tasks, more = self.linear.active_headers(binding.project_id, binding.team_id)
            return {"connection": connection, "index": index, "tasks": tasks, "has_more": more}
        connection = self.connect(repository)
        binding = connection.binding
        documents = self.linear.documents(binding.project_id)
        index = next((doc for doc in documents if doc.id == binding.context_document_id), None)
        require(index and index.content.splitlines()[:1] == [context_link(binding.repository_id, binding.ref)]
                and f"https://github.com/{binding.repository}" in repository_urls(index.content),
                "Context changed")
        return {"connection": connection, "index": index,
                "documents": [{"id": doc.id, "title": doc.title, "revision": doc.revision}
                              for doc in documents if doc != index],
                "tasks": self.linear.tasks(binding.project_id)}

    def _mapping(self, team, mapping):
        mapping = validate_mapping(mapping)
        states = self.linear.states(team)
        require(set(mapping.values()) <= set(states), "Unknown or archived state", Failure.INVALID)
        require(all(states[key].terminal == (label == "done") for label, key in mapping.items()),
                "Only done may map to a completed state", Failure.INVALID)
        return mapping

    def state_id(self, binding, logical, mapping):
        require(logical in STATES, "Unknown logical state", Failure.INVALID)
        if binding.workflow_states is not None:
            require(mapping is None or mapping == binding.workflow_states,
                    "Use the published workflow mapping; review changes separately")
            mapping = binding.workflow_states
        if mapping is not None:
            mapping = self._mapping(binding.team_id, mapping)
            require(logical in mapping, "Workflow state not configured; record handoff without transition",
                    Failure.UNSUPPORTED)
            return mapping[logical]
        states = self.linear.states(binding.team_id)
        matches = [key for key, state in states.items() if state.name.casefold() == logical]
        require(len(matches) == 1, "Specify native workflow state IDs", Failure.AMBIGUOUS)
        require(states[matches[0]].terminal == (logical == "done"), "Native state type mismatch")
        return matches[0]

    def plan(self, repository, title, description, *, mapping=None, regression_of=None):
        binding = self.bound(repository)[1].binding
        require(title.strip() and description.strip(), "Provide task title and acceptance criteria", Failure.INVALID)
        project, team = binding.project_id, binding.team_id
        normalized = title.strip().casefold()
        if regression_of:
            original = self.linear.task(project, identifier(regression_of))
            require(original.team_id == team and original.title.strip().casefold() != normalized,
                    "Use a distinct regression title in the same team")
            original_state = self.linear.states(team).get(original.state_id)
            require(original_state and original_state.terminal, "Expected a completed regression source")
            require(original.url, "Missing native task URL")
            description = description.rstrip() + f"\n\nRegression of {original.url}"
        active, closed, uncertain = [], [], []
        for row in self.linear.search_task_headers(project, title.strip()):
            same_title = row["title"].strip().casefold() == normalized
            if row["state_type"] in ("completed", "canceled", "duplicate"):
                if same_title:
                    closed.append(row["id"])
                continue
            require(row["state_type"] in ("backlog", "triage", "unstarted", "started"),
                    "Unknown candidate state")
            candidate = self.linear.task(project, row["id"])
            require(candidate.state_id == row["state_id"] and candidate.title == row["title"],
                    "Candidate changed during search")
            if same_title and candidate.team_id == team and candidate.description == description:
                active.append(candidate)
            elif same_title or candidate.description == description:
                uncertain.append(row["id"])
        if len(active) == 1 and not uncertain:
            return active[0]
        if active or uncertain:
            ids = [task.id for task in active] + uncertain
            raise HPMError(Failure.AMBIGUOUS, "Review active candidates: " + ", ".join(ids))
        if closed:
            raise HPMError(Failure.CONFLICT, "Closed matches: " + ", ".join(closed)
                           + ". Review scope or use a distinct title for new work")
        state = self.state_id(binding, "backlog", mapping)
        return self.linear.create_task(project, team, title, description, state)

    def work(self, repository, issue, revision, *, state=None, handoff=None, mapping=None, accepted=False):
        _, connection, _ = self.bound(repository)
        binding = connection.binding
        task = self.linear.task(binding.project_id, identifier(issue))
        require(task.team_id == binding.team_id and task.revision == revision, "Task scope or revision changed")
        require(task.owner_id in (None, connection.actor), "Task assigned to another user")
        require(bool(state) != bool(handoff), "Choose a transition or handoff", Failure.INVALID)
        if handoff:
            return self.linear.append(task, handoff)
        if binding.workflow_states and task.state_id == binding.workflow_states["done"]:
            require(state == "done", "Completed task. Use a separate approved follow-up")
        require(state != "done" or accepted is True, "Explicit acceptance required", Failure.APPROVAL)
        target = self.state_id(binding, state, mapping)
        return task if task.state_id == target else self.linear.update_task(task, target)

    def decision(self, repository, title, content, *, revision=None):
        binding = self.bound(repository)[1].binding
        require(title.strip() and content.strip() and title.strip().casefold() != CONTEXT.casefold(),
                "Provide a distinct decision title and rationale", Failure.INVALID)
        documents = self.linear.documents(binding.project_id)
        matches = [doc for doc in documents if doc.title.strip().casefold() == title.strip().casefold()]
        require(len(matches) <= 1, "Multiple documents with this title", Failure.AMBIGUOUS)
        if not matches:
            require(revision is None, "Decision document missing")
            return self.linear.create_document(binding.project_id, title, content)
        doc = matches[0]
        require(doc.id != binding.context_document_id, "Reserved context document")
        if doc.content == content:
            return doc
        require(revision == doc.revision, "Decision changed or revision missing")
        return self.linear.update_document(doc, content)
