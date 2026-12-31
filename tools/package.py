"""Build portable, local marketplace, standalone cloud skill and account-only plugin artifacts."""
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
    cloud = {"hpm/LICENSE": license_text,
             "hpm/SKILL.md": (ROOT / "tools/cloud/SKILL.md").read_bytes()}
    for skill in sorted((ROOT / "skills").glob("*/SKILL.md")):
        path = skill.relative_to(ROOT).as_posix()
        content = skill.read_bytes()
        plugin[path] = content
    for name in ("docs/protocol.md", "docs/providers.md", "examples/project.yaml", "examples/project-v2.yaml",
                 "templates/context.md", "templates/task.md", "templates/handoff.md",
                 "templates/agent.md", "templates/rules.md", "docs/customization.md",
                 "docs/adoption.md", "docs/design.md", "docs/upgrade.md", "templates/agent-legacy.md",
                 "templates/agent-0.3.md", "templates/agent-0.4.0.md", "templates/agent-0.4.1.md",
                 "templates/agent-cloud.md", "templates/agent-0.5.0.md", "templates/agent-0.5.1.md", "docs/cloud-linear.md", "docs/routing.md", "docs/reconciliation.md",
                 *sorted((ROOT / "docs/roles").glob("*.md"))):
        content = (ROOT / name).read_bytes()
        plugin[f"skills/hpm/references/{Path(name).name}"] = content
        if name in ("docs/cloud-linear.md", "templates/task.md", "templates/handoff.md"):
            cloud[f"hpm/references/{Path(name).name}"] = content
    for role in sorted((ROOT / "tools/cloud/roles").glob("*.md")):
        cloud[f"hpm/references/roles/{role.name}"] = role.read_bytes()
    for source in [*sorted((ROOT / "core").glob("*.py")), ROOT / "requirements.txt", ROOT / "templates/agent.md", ROOT / "templates/agent-legacy.md",
                   ROOT / "templates/agent-0.3.md", ROOT / "templates/agent-0.4.0.md", ROOT / "templates/agent-0.4.1.md",
                   ROOT / "templates/agent-cloud.md", ROOT / "templates/agent-0.5.0.md",
                   ROOT / "templates/agent-0.5.1.md", ROOT / "templates/context.md", ROOT / "templates/rules.md"]:
        plugin[f"skills/hpm/scripts/{source.relative_to(ROOT).as_posix()}"] = source.read_bytes()
    local = {f"plugins/hpm/{key}": value for key, value in plugin.items()}
    local[marketplace] = catalog
    (DIST / "hpm-plugin.zip").write_bytes(archive(plugin))
    (DIST / "hpm-codex.zip").write_bytes(archive(local))
    (DIST / "hpm-chatgpt.zip").write_bytes(archive(cloud))

    # Account-specific ChatGPT packaging only; the portable HPM plugin stays
    # agent-neutral and contains no OpenAI app bindings.
    private_manifest = dict(manifest)
    private_manifest.update(
        description="Linear-only HPM cloud product workflow and local Codex handoffs.",
        homepage="https://github.com/xHellia/HPM",
        repository="https://github.com/xHellia/HPM",
        license="MIT",
        author={"name": "xHellia"},
        extensions={"com.openai": {
            "interface": json.loads((ROOT / "tools/cloud/interface.json").read_text(encoding="utf-8")),
            "apps": "./.app.json",
        }},
    )
    native = {("LICENSE" if key == "hpm/LICENSE" else f"skills/{key}"): value
              for key, value in cloud.items()}
    native["plugin.json"] = (json.dumps(private_manifest, ensure_ascii=False, indent=2) + "\n").encode()
    native[".app.json"] = (ROOT / "tools/cloud/apps.json").read_bytes()
    native["assets/hpm.svg"] = (ROOT / "tools/cloud/hpm.svg").read_bytes()
    (DIST / "hpm-native-chatgpt.zip").write_bytes(archive(native))



if __name__ == "__main__":
    build()
