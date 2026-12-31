"""Explicit Linear document review. No background discovery or task edits."""
from difflib import unified_diff
from hashlib import sha256
from pathlib import Path
import re

from .cloud import update_context
from .model import Failure, identifier, require

TEMPLATE = Path(__file__).resolve().parents[1] / "templates" / "context.md"
CLIENTS = "## HPM clients"
HISTORY = re.compile(r"истори|архив|миграци|переход|журнал изменений|history|archive|migration|changelog|release notes", re.I)
PIN = re.compile(r"(?:\bHPM(?:\s+protocol)?\s+v?|/HPM/(?:tree|blob|releases/tag)/v?|protocol_version[\x22': =]+)\d+\.\d+(?:\.\d+)?", re.I)
HEADING = re.compile(r"^(#{1,6})\s+(.+)")
BOOT = re.compile(r"project[ _]bootstrap|AGENTS\.md|\.hpm/(?:rules\.md|project\.yaml)", re.I)
LOCAL = re.compile(r"локальн|local codex|local only", re.I)
IDEAS = re.compile(r"^(#{1,6} )(Идеи в|Ideas in) HPM v?\d+\.\d+(?:\.\d+)?$", re.I)
LABEL = re.compile(r"(\[Engineering Governance[^\]\n]*?)\s+·\s+HPM v?\d+\.\d+(?:\.\d+)?(?=\]\()", re.I)


def scaffold():
    return TEMPLATE.read_text(encoding="utf-8").strip()


def inspect_document(doc, context=False):
    """Suggest only narrowly recognized edits. Other findings need human review."""
    lines = doc.content.splitlines(keepends=True)
    findings = []
    history = bool(HISTORY.search(doc.title))
    depth = 0
    fence = None
    local = False
    if PIN.search(doc.title):
        findings.append({"line": 0, "kind": "historical" if history else "title-pin"})
    clients = []
    for index, raw in enumerate(lines):
        line = raw.rstrip("\r\n")
        if fence:
            if re.fullmatch(r" *" + fence[0] + "{" + str(len(fence)) + r",}\s*", line):
                fence = None
            continue
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if marker:
            fence = marker[1]
            continue
        heading = HEADING.match(line)
        if heading:
            level = len(heading[1])
            if depth and level <= depth:
                depth = 0
            if not depth and HISTORY.search(heading[2]):
                depth = level
            local = bool(LOCAL.search(heading[2]))
        if history or depth or HISTORY.search(line):
            if PIN.search(line):
                findings.append({"line": index + 1, "kind": "historical"})
            continue
        if context and heading and heading[2].strip().casefold() == "hpm clients":
            clients.append(line)
        proposed = line
        if PIN.search(line):
            findings.append({"line": index + 1, "kind": "version-reference"})
            ideas = IDEAS.fullmatch(line)
            if ideas:
                proposed = ideas[1] + ("Работа с идеями" if ideas[2].casefold().startswith("идеи") else "Ideas")
            elif line.startswith("[Engineering Governance"):
                proposed = LABEL.sub(r"\1", line, count=1)
        if context and BOOT.search(line) and not local and not LOCAL.search(line):
            findings.append({"line": index + 1, "kind": "check-client-scope"})
            prefix = "При первом подключении или потере контекста используй [Project Bootstrap]"
            if line.startswith(prefix):
                proposed = "Локальному Codex при первом подключении или потере контекста использовать " + line[line.index("["):]
        if proposed != line:
            lines[index] = proposed + raw[len(line):]
    if context:
        if not clients:
            findings.append({"line": 0, "kind": "missing-client-guidance"})
            if not fence and not history and not re.search(r"(?im)^\s*#+\s*hpm\s+clients\b", doc.content):
                block = scaffold().split("\n## Objective", 1)[0].strip()
                # Insert immediately before the binding, outside user sections.
                for i, line in enumerate(lines):
                    if line.rstrip() == "## HPM cloud binding":
                        eol = "\r\n" if line.endswith("\r\n") else "\n"
                        lines.insert(i, block.replace("\n", eol) + eol * 2)
                        break
        elif clients != [CLIENTS]:
            findings.append({"line": 0, "kind": "ambiguous-client-guidance"})
    return findings, "".join(lines)


def review(workflow, repository, document_id=None, *, write=False, reviewed=None):
    require(not write or (document_id and reviewed), "Select one document and its review digest", Failure.APPROVAL)
    repo, connection, index = workflow.bound(repository)
    binding = connection.binding
    provider = workflow.linear
    if document_id:
        doc = index if document_id == index.id else provider.document(binding.project_id, identifier(document_id))
        docs = [doc]
    else:
        docs = workflow.linear.documents(binding.project_id)
        require([d for d in docs if d.title.casefold() == "hpm context"] == [index],
                "Resolve duplicate or changed HPM Context before review")
    ready = update_context(index.content, binding) == index.content
    report = {"context_id": index.id, "binding_in_sync": ready, "scanned": len(docs),
              "documents": [], "applied": False}
    for doc in docs:
        require(doc.project_id == binding.project_id, "Unexpected document scope")
        findings, proposed = inspect_document(doc, doc.id == index.id)
        if not findings:
            continue
        item = {"id": doc.id, "title": doc.title, "findings": findings}
        report["documents"].append(item)
        if proposed == doc.content or not document_id:
            continue
        require(doc.id == index.id or doc.title.casefold() != "hpm context", "Conflicting context")
        item["diff"] = "".join(unified_diff(doc.content.splitlines(True), proposed.splitlines(True),
                                            fromfile=doc.id, tofile=doc.id, n=0))
        inputs = (repo.id, repo.revision, binding.project_id, index.id, index.revision,
                  doc.id, doc.revision, doc.title, doc.content, proposed)
        digest = sha256(repr(inputs).encode()).hexdigest()
        item["review_sha256"] = digest
        if write:
            require(ready and reviewed == digest, "Unsynchronized binding or stale review", Failure.APPROVAL)
            require(workflow.bound(repository) == (repo, connection, index), "Project changed during review")
            if doc.id == index.id:
                require(update_context(proposed, binding) == proposed, "Binding would change")
            updated = provider.update_document(doc, proposed)
            require(updated.id == doc.id and updated.project_id == doc.project_id
                    and updated.content == proposed, "Verify saved document before retrying")
            report["applied"] = True
    return report
