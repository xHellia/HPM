"""Minimal cloud-readable binding in the existing Linear context document."""
import json
import re

from .model import Failure, require

HEADING = "## HPM cloud binding"
FENCE = chr(96) * 3
BLOCK = re.compile(r"^## HPM cloud binding[ \t]*\r?\n\s*" + FENCE + r"json[ \t]*\r?\n(.*?)\r?\n" + FENCE + r"[ \t]*(?=\r?\n|$)", re.DOTALL | re.MULTILINE)


def projection(binding):
    require(binding.protocol_version == "0.5" and binding.workflow_states is not None,
            "Publish a protocol 0.5 binding first", Failure.UNSUPPORTED)
    return {key: getattr(binding, key) for key in
            ("protocol_version", "workspace_id", "team_id", "project_id",
             "context_document_id", "workflow_states")}


def update_context(content, binding):
    """Preserve surrounding user text. Refuse ambiguous or conflicting identity."""
    desired = projection(binding)
    match = BLOCK.search(content)
    # Treat noncanonical headings as ambiguous, never append a second section.
    count = len(re.findall(r"(?im)^[ \t]*#{1,6}[ \t]*hpm[ \t]+cloud[ \t]+binding\b", content))
    require(count == (1 if match else 0), "Malformed or duplicate HPM cloud binding")
    fence = chr(96) * 3
    body = f"{HEADING}\n\n{fence}json\n{json.dumps(desired, ensure_ascii=False, indent=2)}\n{fence}"
    if match:
        try:
            current = json.loads(match[1])
        except (ValueError, TypeError):
            require(False, "Malformed HPM cloud binding", Failure.INVALID)
        require(isinstance(current, dict) and set(current) == set(desired),
                "Review unknown cloud binding fields")
        require(current["protocol_version"] == desired["protocol_version"],
                "Unknown cloud binding version. Review with a compatible client", Failure.UNSUPPORTED)
        require(all(current[k] == desired[k] for k in
                    ("workspace_id", "team_id", "project_id", "context_document_id")),
                "Conflicting Linear cloud binding identity")
        if current == desired:
            return content
        return content[:match.start()] + body + content[match.end():]
    return content + ("\n" if content.endswith("\n") else "\n\n") + body + "\n"
