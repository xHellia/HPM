"""Targeted offline HPM updates and separate instruction audits."""
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import re

import yaml

from .instructions import Change, TARGETS, DEFAULT_TARGETS, apply, managed, read, render_template, template
from .model import Binding, Failure, repository_name, require

CONFIG = ".hpm/project.yaml"
RULES = ".hpm/rules.md"
RELEASE = "0.5.2"
UPDATE_SOURCES = (*TARGETS.values(), RULES)
AUDIT_SOURCES = (*UPDATE_SOURCES, "docs/PROJECT_BOOTSTRAP.md", "docs/ENGINEERING_GOVERNANCE.md")
TOPICS = {
    "handoff": r"handoff|передач|передай|следующ\w* шаг",
    "context": r"context|контекст|bootstrap",
    "acceptance": r"acceptance|при[её]мк|\bdone\b",
    "design": r"figma|дизайн|\bui\b",
    "engineering": r"\b(?:git|ci|pr|lint|apk)\b|сборк|тесты",
    "safety": r"safety|security|privacy|безопасн|конфиденц",
}
PIN = re.compile(r"(?:\bhpm(?:\s+protocol)?\s+v?|/HPM/tree/v)0\.(?:[1234]\b|5\.[01]\b)", re.I)


def snapshot(root, extra, *, audit=False):
    paths = set(AUDIT_SOURCES if audit else UPDATE_SOURCES) | {CONFIG}
    for path in extra:
        parts = path.split("/")
        require(path.endswith(".md") and "\\" not in path and ":" not in path
                and not {".", "..", "", ".git"}.intersection(parts),
                "Use project-relative Markdown paths", Failure.INVALID)
        paths.add(path)
    require(len(paths) <= 64, "Too many review sources", Failure.INVALID)
    files = {path: read(root, path) for path in sorted(paths)}
    require(all(files[path] is not None for path in extra), "Missing review source", Failure.NOT_FOUND)
    return files


def unmanaged_lines(raw):
    inside = False
    for number, line in enumerate(raw.decode("utf-8").splitlines(), 1):
        if line.startswith("<!-- HPM:BEGIN "):
            inside = True
        if inside:
            if line.startswith("<!-- HPM:END -->"):
                inside = False
            continue
        yield number, line


def pin_candidates(files):
    """Only selected files; historical mentions still require judgment."""
    return [{"path": path, "line": number}
            for path, raw in files.items() if raw is not None and path != CONFIG
            for number, line in unmanaged_lines(raw) if PIN.search(line)]


def inventory(files):
    """Report line locations only. A repeated topic is not a semantic verdict."""
    sections, copies, topics, pins = [], {}, {}, []
    for path, raw in files.items():
        if raw is None or path == CONFIG:
            continue
        if b"HPM:BEGIN" in raw or b"HPM:END" in raw:
            managed(raw, b"validate markers only")
        sections.append({"path": path, "lines": len(raw.decode("utf-8").splitlines())})
        for number, line in unmanaged_lines(raw):
            location = {"path": path, "line": number}
            stripped = line.strip()
            if len(stripped) >= 12 and not stripped.startswith("#"):
                copies.setdefault(stripped, []).append(location)
            if PIN.search(line):
                pins.append(location)
            for topic, pattern in TOPICS.items():
                if re.search(pattern, line, re.I):
                    topics.setdefault(topic, {}).setdefault(path, []).append(number)
    return {"sources": sections, "legacy_version_references": pins,
            "repeated_lines": [refs for refs in copies.values() if len(refs) > 1],
            "shared_topics": {k: v for k, v in topics.items() if len(v) > 1},
            "review": "Compare semantics against HPM and project requirements per docs/upgrade.md. "
                      "No project-authored text is removed by this command."}


def update_config(raw, target):
    # Only change the version scalar. Preserve comments, formatting, quotes and CRLF.
    text = raw.decode("utf-8")
    root = yaml.compose(text, Loader=yaml.BaseLoader)
    node = next(v for k, v in root.value if k.value == "protocol_version")
    start, end = node.start_mark.index, node.end_mark.index
    value = text[start:end]
    source = node.value
    require(source in ("0.2", "0.3", "0.4") and value in (source, f"'{source}'", f'"{source}"'),
            "Review nonstandard version encoding manually")
    new = (text[:start] + value.replace(source, target.protocol_version) + text[end:]).encode()
    require(Binding.load(new) == target, "Unexpected change to binding")
    return new


def prepare(files, repo):
    raw = files[CONFIG]
    require(raw is not None, "No binding. Audit existing project first", Failure.NOT_FOUND)
    current = Binding.load(raw)
    require(repository_name(repo).casefold() == current.repository.casefold(), "Wrong project repository")
    require(current.workflow_states is not None, "Review a schema-2 mapping first", Failure.UNSUPPORTED)
    require(files[RULES] is not None, "Missing project rules. Restore or review before upgrading")
    target = replace(current, protocol_version="0.5")
    changes = []
    for client, path in TARGETS.items():
        old = files[path]
        marked = old is not None and (b"HPM:BEGIN" in old or b"HPM:END" in old)
        if client not in DEFAULT_TARGETS and not marked:
            continue
        new = managed(old, template(target, client))
        if marked and new != old:
            previous = [template(replace(target, protocol_version=v)) for v in ("0.2", "0.3", "0.4")]
            previous.append(render_template(target, "agent-0.4.0.md"))
            if client != "chatgpt":
                previous.extend(render_template(target, name) for name in ("agent-0.5.0.md", "agent-0.5.1.md"))
            require(any(managed(old, body) == old for body in previous),
                    f"Unknown managed template in {path}. Review manually")
        if new != old:
            changes.append(Change(path, old, new))
    if target != current:
        changes.append(Change(CONFIG, raw, update_config(raw, target)))
    return current, changes


def run(root, extra=(), *, repo=None, write=False, reviewed=None, diff=False):
    root = Path(root).resolve(strict=True)
    require(root.is_dir(), "Select a project directory", Failure.INVALID)
    if repo is None:
        require(not write, "Select an explicit repository", Failure.APPROVAL)
        return inventory(snapshot(root, extra, audit=True))
    files = snapshot(root, extra)
    current, changes = prepare(files, repo)
    manifest = {p: sha256(raw).hexdigest() if raw is not None else None for p, raw in files.items()}
    summaries = [change.summary() for change in changes]
    signature = sha256(json.dumps([manifest, summaries], sort_keys=True).encode()).hexdigest()
    if write:
        require(reviewed == signature, "Missing or stale review. Preview again", Failure.APPROVAL)
        require(snapshot(root, extra) == files, "Review inputs changed")
        apply(root, changes)
        expected = {**files, **{c.path: c.after for c in changes}}
        require(snapshot(root, extra) == expected, "Files changed during upgrade. Inspect before retry")
        require(not prepare(expected, repo)[1], "Upgrade readback failed")
    return {"from_protocol": current.protocol_version, "to_protocol": "0.5",
            "target_release": RELEASE, "repository": current.repository, "review_sha256": signature,
            "applied_locally": bool(write and changes), "published": False,
            "changes": [{**c.summary(), **({"diff": c.diff()} if diff else {})} for c in changes],
            "version_pin_candidates": pin_candidates(files)}
