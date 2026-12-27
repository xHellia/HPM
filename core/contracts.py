"""Pure provider-independent identity resolution. No network or credentials."""
from dataclasses import dataclass
from enum import Enum
import re


class State(str, Enum):
    MATCH = "match"
    MISSING = "missing"
    AMBIGUOUS = "ambiguous"
    CONFLICT = "conflict"
    UNAVAILABLE = "unavailable"


@dataclass(frozen=True)
class ProjectRef:
    provider: str
    workspace: str
    project: str


@dataclass(frozen=True)
class Candidate:
    ref: ProjectRef
    repository_id: str | None = None
    eligible: bool = True
    name: str = ""
    repository_urls: tuple[str, ...] = ()
    description: str = ""


@dataclass(frozen=True)
class Resolution:
    state: State
    ref: ProjectRef | None = None


def resolve(repository_id: str, candidates: list[Candidate],
            saved: ProjectRef | None = None, *, complete: bool = True) -> Resolution:
    """Only verified native IDs qualify; incomplete discovery never authorizes creation."""
    if not complete or not isinstance(repository_id, str) or not repository_id.strip():
        return Resolution(State.UNAVAILABLE)
    links = {}
    for candidate in candidates:
        ref = candidate.ref
        if not all(isinstance(value, str) and value.strip() for value in (ref.provider, ref.workspace, ref.project)):
            return Resolution(State.UNAVAILABLE)
        if ref in links and links[ref] != candidate:
            return Resolution(State.CONFLICT)
        links[ref] = candidate
        if candidate.repository_id == repository_id and not candidate.eligible:
            return Resolution(State.CONFLICT)
    matches = {c.ref for c in candidates if c.repository_id == repository_id}
    if saved is not None:
        if saved not in links or links[saved].repository_id != repository_id:
            return Resolution(State.CONFLICT)
        if matches != {saved}:
            return Resolution(State.AMBIGUOUS)
        return Resolution(State.MATCH, saved)
    if len(matches) == 1:
        return Resolution(State.MATCH, next(iter(matches)))
    return Resolution(State.AMBIGUOUS if matches else State.MISSING)


def may_create(result: Resolution, *, approved: bool, writable: bool) -> bool:
    return result.state == State.MISSING and approved is True and writable is True


def repository_urls(text):
    """Accept standalone plain or Linear-normalized Markdown repository links."""
    urls = []
    for line in text.splitlines():
        line = line.strip()
        match = re.fullmatch(r"\[[^\]\n]*\]\((https://github\.com/[^\s()]+)\)", line)
        if match:
            line = match[1]
        if re.fullmatch(r"https://github\.com/[a-zA-Z0-9-]+/[a-zA-Z0-9_.-]+/?", line):
            urls.append(line.rstrip("/"))
    return tuple(urls)
