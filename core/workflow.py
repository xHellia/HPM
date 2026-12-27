"""Orchestrate native reads and writes without a local registry or recovery journal."""
from dataclasses import dataclass

from .contracts import State, resolve
from .model import (Binding, CollaborationProvider, Failure, HPMError, RepositoryProvider,
                    identifier, project_name, repository_name, require)

CONTEXT = "HPM Context"
STATES = ("backlog", "ready", "in progress", "review", "done", "blocked")


def context_link(repository_id, ref):
    return f"HPM GitHub repository ID {repository_id} / Linear project ID {ref.project}"


@dataclass(frozen=True)
class Connection:
    binding: Binding
    revision: str
    commit: str | None
    actor: str


class Workflow:
    def __init__(self, repository: RepositoryProvider, collaboration: CollaborationProvider):
        self.repository = repository
        self.linear = collaboration

    def _discover(self, repo, workspace, team, saved=None):
        candidates = self.linear.projects(workspace, team)
        url = f"https://github.com/{repo.name}"
        for candidate in candidates:
            if candidate.repository_urls:
                same_url = any(item.casefold() == url.casefold() for item in candidate.repository_urls)
                require(same_url == (candidate.repository_id == repo.id),
                        "Linear repository URL and native ID disagree")
        result = resolve(repo.id, candidates, saved)
        if result.state not in (State.MATCH, State.MISSING):
            raise HPMError(Failure(result.state.value), "Resolve project identity before continuing")
        return next((candidate for candidate in candidates if candidate.ref == result.ref), None)

    def connect(self, repository, workspace=None, team=None, *, name=None, approved=False,
                public_approved=False):
        repo = self.repository.read(repository_name(repository))
        saved = Binding.load(repo.config) if repo.config is not None else None
        if saved:
            require(saved.repository_id == repo.id and saved.repository.casefold() == repo.name.casefold(),
                    "Repository identity changed")
            require(workspace in (None, saved.workspace_id) and team in (None, saved.team_id)
                    and name in (None, saved.name), "Selection conflicts with published configuration")
            workspace, team = saved.workspace_id, saved.team_id
        require(workspace and team, "Select a Linear workspace and team", Failure.APPROVAL)
        actor = self.linear.access(identifier(workspace), identifier(team))
        match = self._discover(repo, workspace, team, saved.ref if saved else None)
        url = f"https://github.com/{repo.name}"
        if not saved:
            require(approved is True, "Approve bootstrap for this repository and Linear team", Failure.APPROVAL)
            require(repo.private is True or public_approved is True, "Approve public disclosure of Linear identifiers",
                    Failure.APPROVAL)
            require(repo.writable, "GitHub write access required", Failure.FORBIDDEN)
            require(self.repository.read(repository) == repo, "Repository changed during discovery")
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
                and url in context.content.splitlines(),
                "Context backlink mismatch")
        if saved:
            require(context.id == saved.context_document_id, "Context identifier mismatch")
            return Connection(saved, repo.revision, None, actor)
        binding = Binding(match.name, workspace, team, ref.project, context.id, repo.name, repo.id)
        require(self._discover(repo, workspace, team, ref) == match, "Project link changed during bootstrap")
        require(context in self.linear.documents(ref.project), "Context changed before publication")
        commit = self.repository.publish(repo, binding.dump())
        verified = self.connect(repository, workspace, team)
        require(verified.binding == binding, "Published binding differs")
        return Connection(binding, verified.revision, commit, verified.actor)

    def context(self, repository):
        connection = self.connect(repository)
        binding = connection.binding
        documents = self.linear.documents(binding.project_id)
        index = next((doc for doc in documents if doc.id == binding.context_document_id), None)
        require(index and index.content.splitlines()[:1] == [context_link(binding.repository_id, binding.ref)]
                and f"https://github.com/{binding.repository}" in index.content.splitlines(),
                "Context changed")
        return {"connection": connection, "index": index,
                "documents": [{"id": doc.id, "title": doc.title, "revision": doc.revision}
                              for doc in documents if doc != index],
                "tasks": self.linear.tasks(binding.project_id)}

    def state_id(self, binding, logical, mapping):
        states = self.linear.states(binding.team_id)
        require(logical in STATES, "Unknown logical state", Failure.INVALID)
        if mapping is not None:
            require(isinstance(mapping, dict) and all(isinstance(value, str) for value in mapping.values())
                    and set(mapping) == set(STATES) and len(set(mapping.values())) == len(STATES)
                    and set(mapping.values()) <= set(states), "Invalid workflow mapping", Failure.INVALID)
            require(all(states[key].terminal == (label == "done") for label, key in mapping.items()),
                    "Only done may map to a completed state", Failure.INVALID)
            return mapping[logical]
        matches = [key for key, state in states.items() if state.name.casefold() == logical]
        require(len(matches) == 1, "Specify the six native state IDs", Failure.AMBIGUOUS)
        require(states[matches[0]].terminal == (logical == "done"), "Native state type mismatch")
        return matches[0]

    def plan(self, repository, title, description, *, mapping=None):
        binding = self.connect(repository).binding
        require(title.strip() and description.strip(), "Provide task title and acceptance criteria", Failure.INVALID)
        matches = [task for task in self.linear.tasks(binding.project_id)
                   if task.title.strip().casefold() == title.strip().casefold()]
        require(len(matches) <= 1, "Multiple tasks with this title", Failure.AMBIGUOUS)
        if matches:
            require(matches[0].description == description and matches[0].team_id == binding.team_id,
                    "Existing task differs")
            return matches[0]
        state = self.state_id(binding, "backlog", mapping)
        return self.linear.create_task(binding.project_id, binding.team_id, title, description, state)

    def work(self, repository, issue, revision, *, state=None, handoff=None, mapping=None, accepted=False):
        connection = self.connect(repository)
        binding = connection.binding
        task = self.linear.task(binding.project_id, identifier(issue))
        require(task.team_id == binding.team_id and task.revision == revision, "Task scope or revision changed")
        require(task.owner_id in (None, connection.actor), "Task assigned to another user")
        require(bool(state) != bool(handoff), "Choose a transition or handoff", Failure.INVALID)
        if handoff:
            return self.linear.append(task, handoff)
        require(state != "done" or accepted is True, "Explicit acceptance required", Failure.APPROVAL)
        target = self.state_id(binding, state, mapping)
        return task if task.state_id == target else self.linear.update_task(task, target)

    def decision(self, repository, title, content, *, revision=None):
        binding = self.connect(repository).binding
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
