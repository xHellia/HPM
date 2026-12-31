"""Upgrade a synthetic project without GitHub, Linear or user credentials."""
from dataclasses import replace
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile
from unittest.mock import patch

from core import instructions, upgrade
from core.model import Binding, HPMError
from test_governance import BINDING, REPO
from tools import package


class ProjectUpgrade(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        (self.root / ".hpm").mkdir()
        self.config = self.root / upgrade.CONFIG
        self.agents = self.root / "AGENTS.md"
        self.rules = self.root / upgrade.RULES
        self.old = replace(BINDING, protocol_version="0.2")
        self.raw = self.old.dump().replace(b"'0.2'", b'"0.2" # keep').replace(b"\n", b"\r\n")
        self.config.write_bytes(self.raw)
        self.user = "# Existing\r\nОсобые правила приёмки.\r\n".encode()
        self.agents.write_bytes(self.user)
        self.rules.write_text("HPM 0.2.0\nKeep all safety gates.\n", encoding="utf-8")
        instructions.apply(self.root, instructions.plan(self.root))

    def preview(self, **kwargs):
        return upgrade.run(self.root, repo=REPO, **kwargs)

    def test_no_implicit_upgrade(self):
        self.assertEqual(Binding.load(self.config.read_bytes()), self.old)
        self.assertIn(b"contract 1", self.agents.read_bytes())
        self.assertEqual(instructions.plan(self.root), [])
        self.assertEqual(self.config.read_bytes(), self.raw)

    def test_upgrade_preserves_mapping_and_user_text_and_second_client_is_noop(self):
        old_rules = self.rules.read_bytes()
        self.agents.write_bytes(self.agents.read_bytes() + b"Appendix\r\n")
        report = self.preview(diff=True)
        self.assertEqual(self.config.read_bytes(), self.raw)
        self.assertEqual([c["path"] for c in report["changes"]],
                         ["AGENTS.md", ".hpm/chatgpt.md", upgrade.CONFIG])
        self.assertIn("diff", report["changes"][0])
        self.assertFalse(report["published"])
        self.assertTrue(self.preview(write=True, reviewed=report["review_sha256"])["applied_locally"])
        self.assertEqual(self.config.read_bytes(), self.raw.replace(b'"0.2"', b'"0.5"'))
        self.assertEqual(Binding.load(self.config.read_bytes()), BINDING)
        self.assertTrue(self.agents.read_bytes().startswith(self.user))
        self.assertTrue(self.agents.read_bytes().endswith(b"Appendix\r\n"))
        self.assertEqual(self.rules.read_bytes(), old_rules)
        self.assertEqual(self.preview()["changes"], [])
        self.assertEqual(instructions.plan(self.root), [])
        self.assertTrue(self.preview()["version_pin_candidates"])

    def test_upgrade_from_03_preserves_existing_binding(self):
        old = replace(self.old, protocol_version="0.3")
        self.config.write_bytes(self.raw.replace(b"0.2", b"0.3"))
        instructions.apply(self.root, instructions.plan(self.root))
        self.assertIn(b"/tree/v0.3.0", self.agents.read_bytes())
        self.assertEqual(Binding.load(self.config.read_bytes()), old)
        report = self.preview()
        self.preview(write=True, reviewed=report["review_sha256"])
        self.assertEqual(Binding.load(self.config.read_bytes()), BINDING)
        self.assertTrue(self.agents.read_bytes().startswith(self.user))
        self.assertEqual(self.preview()["changes"], [])

    def test_04_update_stays_targeted_and_keeps_binding_fields(self):
        raw = self.raw.replace(b"0.2", b"0.4")
        self.config.write_bytes(raw)
        prior = instructions.render_template(BINDING, "agent-0.4.1.md")
        self.agents.write_bytes(instructions.managed(self.user, prior))
        cloud = self.root / ".hpm/chatgpt.md"
        cloud.write_bytes(instructions.managed(None, prior))
        self.assertEqual(instructions.plan(self.root), [])
        self.rules.write_bytes(b"Use HPM 0.4.1\nNo change to safety rules.\n")
        rules = self.rules.read_bytes()
        (self.root / "docs").mkdir()
        # A full audit would read this unrelated conventional document and fail.
        (self.root / "docs/PROJECT_BOOTSTRAP.md").mkdir()
        with patch.object(upgrade, "inventory", side_effect=AssertionError("unexpected audit")):
            report = self.preview(diff=True)
            self.assertEqual(report["target_release"], "0.5.2")
            self.assertEqual((report["from_protocol"], report["to_protocol"]), ("0.4", "0.5"))
            self.assertEqual([c["path"] for c in report["changes"]],
                             ["AGENTS.md", ".hpm/chatgpt.md", upgrade.CONFIG])
            self.assertEqual(report["version_pin_candidates"], [{"path": upgrade.RULES, "line": 1}])
            self.preview(write=True, reviewed=report["review_sha256"])
            self.assertEqual(self.preview()["changes"], [])
        self.assertEqual(self.config.read_bytes(), raw.replace(b'"0.4"', b'"0.5"'))
        self.assertEqual(self.rules.read_bytes(), rules)
        self.assertTrue(self.agents.read_bytes().startswith(self.user))
        self.assertIn(b"/tree/v0.5.2", self.agents.read_bytes())
        self.assertIn(b"HPM Context in Linear (document ID): d.", cloud.read_bytes())
        self.assertNotIn(b"github.com", cloud.read_bytes())

    def test_05_patch_only_updates_local_block_on_request(self):
        raw = self.raw.replace(b"0.2", b"0.5")
        self.config.write_bytes(raw)
        old = instructions.render_template(BINDING, "agent-0.5.0.md")
        self.agents.write_bytes(instructions.managed(self.user, old))
        cloud = self.root / ".hpm/chatgpt.md"
        old_cloud = instructions.managed(None, instructions.template(BINDING, "chatgpt"))
        cloud.write_bytes(old_cloud)
        self.rules.write_bytes(b"Use HPM 0.5.0")
        self.assertEqual(instructions.plan(self.root), [])
        report = self.preview()
        self.assertEqual(report["version_pin_candidates"], [{"path": upgrade.RULES, "line": 1}])
        self.assertEqual([c["path"] for c in report["changes"]], ["AGENTS.md"])
        self.preview(write=True, reviewed=report["review_sha256"])
        self.assertTrue(self.agents.read_bytes().startswith(self.user))
        self.assertIn(b"## HPM handoff", self.agents.read_bytes())
        self.assertEqual(self.config.read_bytes(), raw)
        self.assertEqual(cloud.read_bytes(), old_cloud)
        self.assertEqual(self.preview()["changes"], [])

    def test_patch_from_051_preserves_yaml_and_cloud_file(self):
        self.config.write_bytes(BINDING.dump())
        old = instructions.render_template(BINDING, "agent-0.5.1.md")
        self.agents.write_bytes(instructions.managed(self.user, old))
        cloud = self.root / ".hpm/chatgpt.md"
        body = instructions.managed(None, instructions.template(BINDING, "chatgpt"))
        cloud.write_bytes(body)
        self.assertEqual(instructions.plan(self.root), [])
        preview = self.preview()
        self.assertEqual([c["path"] for c in preview["changes"]], ["AGENTS.md"])
        self.preview(write=True, reviewed=preview["review_sha256"])
        self.assertEqual(self.config.read_bytes(), BINDING.dump())
        self.assertEqual(cloud.read_bytes(), body)
        self.assertEqual(self.preview()["changes"], [])

    def test_reconcile_before_adoption_without_leaking_contents(self):
        self.config.unlink()
        (self.root / "docs").mkdir()
        extra = "docs/Rules.md"
        (self.root / extra).write_text("Keep all safety gates.\nПорядок приёмки", encoding="utf-8")
        report = upgrade.run(self.root, [extra])
        self.assertIn("safety", report["shared_topics"])
        self.assertIn("acceptance", report["shared_topics"])
        self.assertEqual(len(report["repeated_lines"]), 1)
        self.assertNotIn("Keep all", json.dumps(report))
        self.assertFalse(self.config.exists())
        with self.assertRaises(HPMError):
            self.preview()

    def test_excludes_managed_copies(self):
        report = upgrade.run(self.root)
        self.assertEqual(report["repeated_lines"], [])
        self.assertEqual(report["legacy_version_references"], [{"path": upgrade.RULES, "line": 1}])

    def test_stale_review_and_missing_approval(self):
        before = self.agents.read_bytes()
        preview = self.preview()
        with self.assertRaises(HPMError):
            self.preview(write=True)
        self.rules.write_bytes(b"New safety constraint")
        with self.assertRaises(HPMError):
            self.preview(write=True, reviewed=preview["review_sha256"])
        self.assertEqual(self.agents.read_bytes(), before)
        self.assertEqual(self.config.read_bytes(), self.raw)

    def test_scope_and_version_rejection(self):
        with self.assertRaises(HPMError):
            upgrade.run(self.root, repo="another/repo")
        for path in ("../outside.md", "/root.md", "C:/foo.md", "docs/../file.md", "unknown.md"):
            with self.assertRaises(HPMError):
                upgrade.run(self.root, [path])
        for version in (b"0.1", b"0.6", b"0.4.0"):
            with self.assertRaises(HPMError):
                Binding.load(self.raw.replace(b"0.2", version))
        legacy = replace(BINDING, workflow_states=None, protocol_version="0.1")
        self.config.write_bytes(legacy.dump())
        with self.assertRaises(HPMError):
            self.preview()
        with self.assertRaises(HPMError):
            Binding.load(legacy.dump().replace(b"0.1", b"0.5"))

    def test_drift_and_unknown_managed_templates(self):
        for value in (self.agents.read_bytes().replace(b"contract 1", b"edited"),
                      instructions.managed(None, b"unrecognized but checksummed")):
            self.agents.write_bytes(value)
            with self.assertRaises(HPMError):
                self.preview()
            self.assertEqual(self.config.read_bytes(), self.raw)

    def test_resumes_partial_upgrade_and_preserves_optional_clients(self):
        instructions.apply(self.root, instructions.plan(self.root, ["claude"]))
        (self.root / "GEMINI.md").write_bytes(b"User-managed only")
        self.agents.write_bytes(instructions.managed(self.agents.read_bytes(), instructions.template(BINDING)))
        report = self.preview()
        self.assertEqual([c["path"] for c in report["changes"]],
                         [".hpm/chatgpt.md", "CLAUDE.md", upgrade.CONFIG])
        self.preview(write=True, reviewed=report["review_sha256"])
        self.assertEqual((self.root / "GEMINI.md").read_bytes(), b"User-managed only")
        self.assertEqual(self.preview()["changes"], [])

    def test_packaged_upgrade_and_cloud_references(self):
        dist = self.root / "packages"
        with patch.object(package, "DIST", dist):
            package.build()
        with ZipFile(dist / "hpm-codex.zip") as z:
            z.extractall(self.root / "installed")
        cli = self.root / "installed/plugins/hpm/skills/hpm/scripts"
        result = subprocess.run([sys.executable, "-m", "core", "--repo", REPO, "upgrade",
                                 "--project-dir", str(self.root)], cwd=cli, check=True,
                                capture_output=True, text=True)
        self.assertEqual(json.loads(result.stdout)["review_sha256"], self.preview()["review_sha256"])
        with ZipFile(dist / "hpm-chatgpt.zip") as z:
            self.assertIn("hpm/references/cloud-linear.md", z.namelist())
            self.assertNotIn("hpm/references/hpm-upgrade.md", z.namelist())

    def test_online_reconnect_preserves_protocol_without_new_records(self):
        import base64
        from test_pilot import Providers
        from test_governance import MAPPING
        api = Providers()
        client = api.client()
        connected = client.connect(REPO, "w", "t", name="Example", approved=True, mapping=MAPPING)
        self.assertEqual(connected.binding.protocol_version, "0.5")
        before = list(api.writes)
        for version in ("0.2", "0.3", "0.4", "0.5"):
            bound = replace(connected.binding, protocol_version=version)
            api.config = base64.b64encode(bound.dump()).decode()
            self.assertEqual(api.client().connect(REPO).binding, bound)
            self.assertEqual(api.writes, before)

    def test_release_contract(self):
        import yaml
        root = package.ROOT
        version = json.loads((root / "plugin.json").read_text())["version"]
        self.assertEqual(version, "0.5.2")
        self.assertEqual(Binding.load((root / "examples/project-v2.yaml").read_bytes()).protocol_version, "0.5")
        self.assertIn(b"/tree/v0.5.2", instructions.template(BINDING))
        readme = (root / "README.md").read_text(encoding="utf-8")
        self.assertNotRegex(readme, r"(?m)^## HPM \d+\.\d+")
        for skill in (root / "skills").glob("*/SKILL.md"):
            metadata = yaml.safe_load(skill.read_text(encoding="utf-8").split("---", 2)[1])
            self.assertEqual(metadata["name"], skill.parent.name)
            self.assertTrue(metadata["description"].strip())
