"""Provider-neutral records and the closed schema for the first shared profile."""
from dataclasses import asdict, dataclass
from enum import Enum
import re
from typing import Protocol

import yaml

from .contracts import Candidate, ProjectRef

STATES = ("backlog", "ready", "in progress", "review", "done", "blocked")
REQUIRED_STATES = frozenset(("backlog", "ready", "in progress", "done"))


class Failure(str, Enum):
    UNAVAILABLE = "unavailable"
    FORBIDDEN = "forbidden"
    NOT_FOUND = "not_found"
    AMBIGUOUS = "ambiguous"
    CONFLICT = "conflict"
    UNSUPPORTED = "unsupported"
    INVALID = "invalid"
    APPROVAL = "approval_required"


class HPMError(Exception):
    def __init__(self, kind: Failure, message: str):
        super().__init__(message)
        self.kind = kind


def require(condition, message, kind=Failure.CONFLICT):
    if not condition:
        raise HPMError(kind, message)


def identifier(value):
    require(type(value) is str and re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", value),
            "Invalid native identifier", Failure.INVALID)
    return value


def repository_name(value):
    require(type(value) is str and re.fullmatch(r"[a-zA-Z0-9-]+/[a-zA-Z0-9_.-]+", value)
            and value.split("/")[-1] not in (".", ".."),
            "Expected owner/repository", Failure.INVALID)
    return value


def project_name(value):
    require(type(value) is str and value.strip() and len(value) <= 128 and value.isprintable(),
            "Invalid project name", Failure.INVALID)
    return value


def validate_mapping(mapping):
    require(type(mapping) is dict and REQUIRED_STATES <= set(mapping) <= set(STATES),
            "Mapping must include backlog, ready, in progress and done", Failure.INVALID)
    for native in mapping.values():
        identifier(native)
    require(len(set(mapping.values())) == len(mapping),
            "Logical states must map to distinct native IDs", Failure.INVALID)
    return dict(mapping)


@dataclass(frozen=True)
class Repository:
    name: str
    id: str
    branch: str
    revision: str
    private: bool
    writable: bool
    config: bytes | None


@dataclass(frozen=True)
class Binding:
    name: str
    workspace_id: str
    team_id: str
    project_id: str
    context_document_id: str
    repository: str
    repository_id: str
    workflow_states: dict[str, str] | None = None
    protocol_version: str | None = None

    def __post_init__(self):
        mapped = self.workflow_states is not None
        if self.protocol_version is None:
            object.__setattr__(self, "protocol_version", "0.5" if mapped else "0.1")
        require(self.protocol_version in (("0.2", "0.3", "0.4", "0.5") if mapped else ("0.1",)),
                "Unsupported protocol and workflow mapping", Failure.UNSUPPORTED)
        project_name(self.name)
        repository_name(self.repository)
        for key, value in asdict(self).items():
            if key.endswith("_id"):
                identifier(value)
        if self.workflow_states is not None:
            object.__setattr__(self, "workflow_states", validate_mapping(self.workflow_states))

    @property
    def ref(self):
        return ProjectRef("linear", self.workspace_id, self.project_id)

    def dump(self):
        data = asdict(self)
        mapping = data.pop("workflow_states")
        config = {
            "schema_version": 2 if mapping is not None else 1,
            "protocol_version": data.pop("protocol_version"),
            "project": {"name": data.pop("name")},
            "providers": {"tasks": "linear", "documentation": "linear",
                          "repository": "github", "design": "none"},
            "connections": {
                "github": {"repository": data.pop("repository"),
                           "repository_id": data.pop("repository_id")},
                "linear": data,
            },
        }
        if mapping is not None:
            config["workflow_states"] = mapping
        return yaml.safe_dump(config, sort_keys=False, allow_unicode=True).encode()

    @classmethod
    def load(cls, content):
        require(len(content) <= 16384, "Configuration exceeds 16 KiB", Failure.INVALID)
        try:
            # BaseLoader keeps opaque IDs as strings, including numeric GitHub IDs.
            root = yaml.compose(content, Loader=yaml.BaseLoader)
            seen = set()

            def parse(node, depth=0):
                require(depth <= 5 and id(node) not in seen, "Invalid YAML structure", Failure.INVALID)
                seen.add(id(node))
                if isinstance(node, yaml.ScalarNode):
                    return node.value
                require(isinstance(node, yaml.MappingNode), "Expected mapping", Failure.INVALID)
                values = {}
                for key, value in node.value:
                    key = parse(key, depth + 1)
                    require(isinstance(key, str) and key not in values, "Invalid or duplicate key", Failure.INVALID)
                    values[key] = parse(value, depth + 1)
                return values

            data = parse(root)
            connections = data["connections"]
            binding = cls(**data["project"], **connections["linear"], **connections["github"],
                          workflow_states=data.get("workflow_states"), protocol_version=data["protocol_version"])
            require(data == yaml.load(binding.dump(), Loader=yaml.BaseLoader),
                    "Unsupported schema, provider profile or extra fields", Failure.UNSUPPORTED)
            return binding
        except (yaml.YAMLError, TypeError, KeyError, RecursionError, UnicodeError, ValueError):
            raise HPMError(Failure.INVALID, "Invalid project configuration") from None


@dataclass(frozen=True)
class Document:
    id: str
    project_id: str
    title: str
    content: str
    revision: str


@dataclass(frozen=True)
class TaskState:
    name: str
    terminal: bool


@dataclass(frozen=True)
class Task:
    id: str
    project_id: str
    team_id: str
    title: str
    description: str
    state_id: str
    owner_id: str | None
    revision: str
    url: str | None = None


@dataclass(frozen=True)
class Handoff:
    changes: str
    tests: str
    unrun: str
    published: str
    unpublished: str
    blockers: str
    next_action: str
    acceptance: str

    def render(self, task=None):
        fields = asdict(self)
        require(all(isinstance(v, str) and v.strip() for v in fields.values()),
                "Complete every handoff field", Failure.INVALID)
        if task:
            fields = {"native_task_id": task.id, "task_revision": task.revision, **fields}
        return "## HPM handoff\n\n" + "\n\n".join(
            f"**{key.replace('_', ' ').title()}**\n\n{value}" for key, value in fields.items())


class RepositoryProvider(Protocol):
    def read(self, name: str) -> Repository: ...
    def publish(self, expected: Repository, config: bytes) -> str: ...


class CollaborationProvider(Protocol):
    def access(self, workspace: str, team: str) -> str: ...
    def project(self, workspace: str, team: str, project: str) -> Candidate: ...
    def projects(self, workspace: str, team: str) -> list[Candidate]: ...
    def create_project(self, workspace: str, team: str, repo: Repository, name: str) -> ProjectRef: ...
    def adopt_project(self, workspace: str, team: str, repo: Repository, expected: Candidate) -> ProjectRef: ...
    def document(self, project: str, doc_id: str) -> Document: ...
    def documents(self, project: str) -> list[Document]: ...
    def create_document(self, project: str, title: str, content: str) -> Document: ...
    def update_document(self, expected: Document, content: str) -> Document: ...
    def active_headers(self, project: str, team: str) -> tuple[list[dict], bool]: ...
    def search_task_headers(self, project: str, term: str, *, limit: int = 5) -> list[dict]: ...
    def tasks(self, project: str) -> list[Task]: ...
    def task(self, project: str, issue: str) -> Task: ...
    def create_task(self, project: str, team: str, title: str, description: str, state: str) -> Task: ...
    def update_task(self, expected: Task, state: str) -> Task: ...
    def states(self, team: str) -> dict[str, TaskState]: ...
    def handoffs(self, issue: str, *, latest: bool = False) -> list[dict]: ...
    def append(self, expected: Task, evidence: Handoff) -> str: ...
