"""Provider/agent-independent generation; no network, credentials or Git writes."""
from dataclasses import dataclass
from difflib import unified_diff
from hashlib import sha256
from pathlib import Path
import os
import re
import tempfile

from .model import Binding, Failure, require

TEMPLATES = Path(__file__).resolve().parents[1] / "templates"
START = b"<!-- HPM:BEGIN sha256="
END = b"<!-- HPM:END -->"
TARGETS = {"agents": "AGENTS.md", "chatgpt": ".hpm/chatgpt.md",
           "claude": "CLAUDE.md", "gemini": "GEMINI.md"}
DEFAULT_TARGETS = ("agents", "chatgpt")


def digest(body):
    return sha256(body.replace(b"\r\n", b"\n")).hexdigest().encode("ascii")


def managed(existing, body):
    """Only replace an intact HPM-owned block; reject drift or ambiguous markers."""
    body = body.replace(b"\r\n", b"\n").rstrip(b"\n") + b"\n"
    block = START + digest(body) + b" -->\n" + body + END + b"\n"
    if existing is None:
        return block
    existing.decode("utf-8")  # Never edit opaque/binary files.
    if b"HPM:BEGIN" not in existing and b"HPM:END" not in existing:
        separator = b"" if not existing else (b"\n" if existing.endswith(b"\n") else b"\n\n")
        return existing + separator + block
    require(existing.count(b"HPM:BEGIN") == existing.count(b"HPM:END") == 1,
            "Ambiguous HPM instruction markers")
    pattern = rb"(?m)^<!-- HPM:BEGIN sha256=([0-9a-f]{64}) -->\r?\n(.*?)^<!-- HPM:END -->\r?\n?"
    match = re.search(pattern, existing, flags=re.DOTALL)
    require(match is not None and digest(match[2]) == match[1],
            "Managed instruction block was edited; review before updating")
    if digest(match[2]) == digest(body):
        return existing
    if b"\r\n" in match[0]:
        block = block.replace(b"\n", b"\r\n")
    return existing[:match.start()] + block + existing[match.end():]


@dataclass(frozen=True)
class Change:
    path: str
    before: bytes | None
    after: bytes

    def diff(self):
        before = (self.before or b"").decode("utf-8").splitlines(keepends=True)
        after = self.after.decode("utf-8").splitlines(keepends=True)
        return "".join(unified_diff(before, after, fromfile=self.path if self.before is not None else "/dev/null",
                                    tofile=self.path))

    def summary(self):
        return {"path": self.path, "action": "create" if self.before is None else "update",
                "before_sha256": sha256(self.before).hexdigest() if self.before is not None else None,
                "after_sha256": sha256(self.after).hexdigest()}


def read(root, relative):
    path = root
    for segment in Path(relative).parts:
        path = path / segment
        require(not path.is_symlink(), f"Refusing symlink: {relative}")
    require(not path.exists() or path.is_file(), f"Expected regular file: {relative}")
    if not path.exists():
        return None
    require(path.stat().st_size <= 1024 * 1024, f"File too large: {relative}", Failure.INVALID)
    return path.read_bytes()


def template(binding, client="agents"):
    if binding.protocol_version == "0.5":
        name = "agent-cloud.md" if client == "chatgpt" else "agent.md"
    else:
        name = {"0.4": "agent-0.4.1.md", "0.3": "agent-0.3.md"}.get(
            binding.protocol_version, "agent-legacy.md")
    return render_template(binding, name)


def render_template(binding, name):
    return ((TEMPLATES / name).read_bytes()
            .replace(b"@REPOSITORY@", binding.repository.encode())
            .replace(b"@CONTEXT_ID@", binding.context_document_id.encode()))


def plan(root, targets=DEFAULT_TARGETS, *, binding_content=None):
    """Pure preview relative to a selected project root; preserve all existing rules."""
    root = Path(root).resolve(strict=True)
    require(root.is_dir(), "Select an existing project directory", Failure.INVALID)
    config = read(root, ".hpm/project.yaml")
    require(binding_content is None or config is None or config == binding_content,
            "Existing binding differs; review migration separately")
    selected = binding_content if binding_content is not None else config
    require(selected is not None, "Project binding required", Failure.NOT_FOUND)
    binding = Binding.load(selected)
    require(not (root / ".hpm").exists() or (root / ".hpm").is_dir(),
            "Expected .hpm directory")
    require(targets and len(set(targets)) == len(targets) and set(targets) <= set(TARGETS),
            "Invalid instruction targets", Failure.INVALID)
    changes = []
    if config is None:
        changes.append(Change(".hpm/project.yaml", None, selected))
    for target in targets:
        path = TARGETS[target]
        before = read(root, path)
        # A patch update is explicit, even though the protocol version is unchanged.
        pinned = {"0.4": ("agent-0.4.0.md",),
                  "0.5": ("agent-0.5.0.md", "agent-0.5.1.md") if target != "chatgpt" else ()}
        if before is not None and any(managed(before, render_template(binding, name)) == before
                                      for name in pinned.get(binding.protocol_version, ())):
            continue
        after = managed(before, template(binding, target))
        if before != after:
            changes.append(Change(path, before, after))
    if read(root, ".hpm/rules.md") is None:
        changes.append(Change(".hpm/rules.md", None, (TEMPLATES / "rules.md").read_bytes()))
    return changes


def apply(root, changes):
    """Apply a reviewed plan; compare all files first and recheck each before writing."""
    root = Path(root).resolve(strict=True)
    for change in changes:
        require(read(root, change.path) == change.before, f"File changed: {change.path}")
    for change in changes:
        require(read(root, change.path) == change.before, f"File changed: {change.path}")
        path = root / change.path
        path.parent.mkdir(exist_ok=True, parents=True)
        # Exclusive creation avoids overwriting an unexpected newly created file.
        if change.before is None:
            with path.open("xb") as output:
                output.write(change.after)
        else:
            fd, temporary = tempfile.mkstemp(dir=path.parent)
            try:
                with os.fdopen(fd, "wb") as output:
                    output.write(change.after)
                os.chmod(temporary, path.stat().st_mode & 0o777)
                require(read(root, change.path) == change.before, f"File changed: {change.path}")
                os.replace(temporary, path)
            finally:
                if os.path.exists(temporary):
                    os.unlink(temporary)
