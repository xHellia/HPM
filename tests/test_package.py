"""Check all four distributable HPM packages without touching a real account."""
import json
from pathlib import Path, PurePosixPath
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from tools import package


class DistributionTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.dist = Path(directory.name)
        with patch.object(package, "DIST", self.dist):
            package.build()

    def test_archives_are_complete_and_reproducible(self):
        expected = {
            "hpm-plugin.zip", "hpm-codex.zip", "hpm-chatgpt.zip",
            "hpm-native-chatgpt.zip",
        }
        self.assertEqual({p.name for p in self.dist.iterdir()}, expected)
        first = {p.name: p.read_bytes() for p in self.dist.iterdir()}
        with patch.object(package, "DIST", self.dist):
            package.build()
        self.assertEqual(first, {p.name: p.read_bytes() for p in self.dist.iterdir()})
        for name in expected:
            with self.subTest(archive=name), ZipFile(self.dist / name) as bundle:
                self.assertIsNone(bundle.testzip())
                names = bundle.namelist()
                self.assertEqual(len(names), len(set(names)))
                for path in names:
                    self.assertFalse(PurePosixPath(path).is_absolute())
                    self.assertNotIn("..", PurePosixPath(path).parts)
                    self.assertNotIn("__pycache__", PurePosixPath(path).parts)

    def test_client_packages_share_version_and_contracts(self):
        root = package.ROOT
        manifest = json.loads((root / "plugin.json").read_text(encoding="utf-8"))
        with (
            ZipFile(self.dist / "hpm-plugin.zip") as portable,
            ZipFile(self.dist / "hpm-codex.zip") as codex,
            ZipFile(self.dist / "hpm-chatgpt.zip") as cloud,
            ZipFile(self.dist / "hpm-native-chatgpt.zip") as native,
        ):
            self.assertEqual(json.loads(portable.read("plugin.json")), manifest)
            self.assertEqual(json.loads(native.read("plugin.json"))["version"], manifest["version"])
            for name in portable.namelist():
                self.assertEqual(portable.read(name), codex.read("plugins/hpm/" + name))
            self.assertEqual([n for n in native.namelist() if n.endswith("/SKILL.md")],
                             ["skills/hpm/SKILL.md"])
            self.assertEqual(native.read("skills/hpm/SKILL.md"), cloud.read("hpm/SKILL.md"))
            self.assertNotEqual(portable.read("skills/hpm/SKILL.md"), native.read("skills/hpm/SKILL.md"))
            self.assertEqual(set(json.loads(native.read(".app.json"))["apps"]), {"linear"})
            for ref in ("routing", "analyst", "pm", "po", "ux", "architect", "developer", "agent-0.3", "agent-0.4.0", "agent-0.4.1", "agent-cloud", "cloud-linear", "reconciliation"):
                self.assertIn(f"skills/hpm/references/{ref}.md", portable.namelist())
            for ref in ("cloud-linear.md", "task.md", "handoff.md"):
                name = "skills/hpm/references/" + ref
                self.assertEqual(portable.read(name), cloud.read(name.replace("skills/hpm/", "hpm/")))
                self.assertEqual(portable.read(name), native.read(name))
            self.assertNotIn("skills/hpm/references/upgrade.md", native.namelist())
            entry = native.read("skills/hpm/SKILL.md").decode()
            self.assertIn("protocol 0.5", entry)
            for role in ("analyst", "pm", "po", "ux", "architect", "developer"):
                name = f"hpm/references/roles/{role}.md"
                self.assertIn(f"{role}.md", entry)
                self.assertEqual(native.read("skills/" + name), cloud.read(name))
                self.assertNotEqual(cloud.read(name), portable.read(f"skills/hpm/references/{role}.md"))
            for filename in ("agent-0.5.0.md", "agent-0.5.1.md", "context.md"):
                self.assertIn("skills/hpm/scripts/templates/" + filename, portable.namelist())
            self.assertIn("skills/hpm/scripts/core/context_audit.py", portable.namelist())
            self.assertEqual(portable.read("LICENSE"), cloud.read("hpm/LICENSE"))
            self.assertEqual(portable.read("LICENSE"), native.read("LICENSE"))
            self.assertNotIn(".app.json", portable.namelist())
            self.assertIn(".app.json", native.namelist())
            self.assertIn("skills/hpm/scripts/core/__main__.py", portable.namelist())
            self.assertFalse(any(n.startswith("skills/hpm/scripts/") for n in native.namelist()))
