"""Build a portable plugin, a local marketplace and one self-contained cloud skill."""
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"


def archive(files):
    buffer = BytesIO()
    with ZipFile(buffer, "w", compression=ZIP_DEFLATED) as bundle:
        for path, content in sorted(files.items()):
            entry = ZipInfo(path)
            entry.compress_type = ZIP_DEFLATED
            entry.external_attr = 0o100644 << 16
            # Keep text assets identical across Git checkouts with different line endings.
            bundle.writestr(entry, content.replace(b"\r\n", b"\n"))
    return buffer.getvalue()


def build():
    DIST.mkdir(exist_ok=True)
    manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    marketplace = ".agents/plugins/marketplace.json"
    catalog = (ROOT / "tools/marketplace.json").read_bytes()
    entry, = json.loads(catalog)["plugins"]
    if entry["name"] != manifest["name"] or entry["source"]["path"] != "./plugins/hpm":
        raise ValueError("Marketplace entry does not match the plugin")
    plugin = {"plugin.json": (ROOT / "plugin.json").read_bytes()}
    license_text = (ROOT / "LICENSE").read_bytes()
    plugin["LICENSE"] = license_text
    cloud = {"hpm/LICENSE": license_text}
    for skill in sorted((ROOT / "skills").glob("*/SKILL.md")):
        path = skill.relative_to(ROOT).as_posix()
        content = skill.read_bytes()
        plugin[path] = content
        if skill.parent.name == "hpm":
            cloud["hpm/SKILL.md"] = content
        else:
            _, _, body = content.decode().split("---", 2)
            cloud[f"hpm/references/{skill.parent.name}.md"] = body.strip().encode()
    for name in ("docs/protocol.md", "docs/providers.md", "examples/project.yaml", "examples/project-v2.yaml",
                 "templates/context.md", "templates/task.md", "templates/handoff.md",
                 "templates/agent.md", "templates/rules.md", "docs/customization.md",
                 "docs/adoption.md", "docs/design.md"):
        content = (ROOT / name).read_bytes()
        plugin[f"skills/hpm/references/{Path(name).name}"] = content
        cloud[f"hpm/references/{Path(name).name}"] = content
    for source in [*sorted((ROOT / "core").glob("*.py")), ROOT / "requirements.txt", ROOT / "templates/agent.md", ROOT / "templates/rules.md"]:
        plugin[f"skills/hpm/scripts/{source.relative_to(ROOT).as_posix()}"] = source.read_bytes()
    local = {f"plugins/hpm/{key}": value for key, value in plugin.items()}
    local[marketplace] = catalog
    (DIST / "hpm-plugin.zip").write_bytes(archive(plugin))
    (DIST / "hpm-codex.zip").write_bytes(archive(local))
    (DIST / "hpm-chatgpt.zip").write_bytes(archive(cloud))


if __name__ == "__main__":
    build()
