"""Pure provider-independent identity resolution. No network or credentials."""
from dataclasses import dataclass
from enum import Enum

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

@dataclass(frozen=True)
class Resolution:
    state: State
    ref: ProjectRef | None = None

def resolve(repository_id: str, candidates: list[Candidate],
            saved: ProjectRef | None = None, *, complete: bool = True) -> Resolution:
    """Only verified native IDs qualify; incomplete discovery never authorizes creation."""
    if not complete or not repository_id:
        return Resolution(State.UNAVAILABLE)
    matches = {c.ref for c in candidates if c.repository_id == repository_id}
    if saved is not None:
        records = [c for c in candidates if c.ref == saved]
        if not records or any(c.repository_id != repository_id for c in records):
            return Resolution(State.CONFLICT)
        if matches != {saved}:
            return Resolution(State.AMBIGUOUS)
        return Resolution(State.MATCH, saved)
    if len(matches) == 1:
        return Resolution(State.MATCH, next(iter(matches)))
    return Resolution(State.AMBIGUOUS if matches else State.MISSING)

def may_create(result: Resolution, *, approved: bool, writable: bool) -> bool:
    return result.state == State.MISSING and approved and writable
