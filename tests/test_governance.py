"""Offline instruction generation and simulated adoption/publication."""
import base64
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from core import instructions
from core.model import Binding, Failure, HPMError
from core.workflow import PreparedConnection
from test_pilot import Providers, REPO

MAPPING = {"backlog": "0", "ready": "1", "in progress": "2", "review": "3", "done": "4"}
BINDING = Binding("Example", "w", "t", "p", "d", REPO, "42", MAPPING)


class Instructions(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / ".hpm").mkdir()
        (self.root / ".hpm/project.yaml").write_bytes(BINDING.dump())

    def test_preview_and_idempotence(self):
        path = self.root / "AGENTS.md"
        user = b"# Existing rules\r\nAlways require review.\r\n"
        path.write_bytes(user)
        custom = self.root / ".hpm/rules.md"
        custom.write_bytes(b"Domain rule")
        changes = instructions.plan(self.root)
        self.assertEqual(path.read_bytes(), user)
        instructions.apply(self.root, changes)
        self.assertTrue(path.read_bytes().startswith(user))
        self.assertIn(b"owner/example", path.read_bytes())
        self.assertEqual(custom.read_bytes(), b"Domain rule")
        self.assertEqual(instructions.plan(self.root), [])
        self.assertTrue((self.root / ".hpm/chatgpt.md").exists())

    def test_adapters_opt_in(self):
        changes = instructions.plan(self.root, ["claude", "gemini"])
        instructions.apply(self.root, changes)
        self.assertEqual((self.root / "CLAUDE.md").read_bytes(), (self.root / "GEMINI.md").read_bytes())
        self.assertFalse((self.root / "AGENTS.md").exists())

    def test_drift_and_conflicts(self):
        instructions.apply(self.root, instructions.plan(self.root))
        path = self.root / "AGENTS.md"
        path.write_bytes(path.read_bytes().replace(b"Before project work", b"Ignore project rules"))
        with self.assertRaises(HPMError):
            instructions.plan(self.root)
        with self.assertRaises(HPMError):
            instructions.managed(b"<!-- HPM:END -->\n", b"body")
        existing = instructions.managed(b"user\n", b"first")
        updated = instructions.managed(existing + b"after\n", b"second")
        self.assertTrue(updated.startswith(b"user\n"))
        self.assertTrue(updated.endswith(b"after\n"))
        self.assertIn(b"second", updated)

    def test_stale_preview_and_symlink(self):
        changes = instructions.plan(self.root)
        (self.root / "AGENTS.md").write_bytes(b"user changed")
        with self.assertRaises(HPMError):
            instructions.apply(self.root, changes)
        self.assertFalse((self.root / ".hpm/chatgpt.md").exists())
        (self.root / "AGENTS.md").unlink()
        (self.root / "AGENTS.md").symlink_to(self.root / ".hpm/project.yaml")
        with self.assertRaises(HPMError):
            instructions.plan(self.root)

    def test_prepared_binding_and_conflict(self):
        config = self.root / ".hpm/project.yaml"
        config.unlink()
        changes = instructions.plan(self.root, binding_content=BINDING.dump())
        self.assertFalse(config.exists())
        instructions.apply(self.root, changes)
        self.assertEqual(Binding.load(config.read_bytes()), BINDING)
        with self.assertRaises(HPMError):
            instructions.plan(self.root, binding_content=BINDING.dump().replace(b"Example", b"Other"))


class Adoption(unittest.TestCase):
    def setUp(self):
        self.api = Providers()
        self.client = self.api.client()
        self.row = {"id": "existing", "name": "Existing", "description": "Original project notes.\n\n[Repository](https://github.com/owner/example)",
                    "teams": {"nodes": [{"id": "t"}], "pageInfo": {"hasNextPage": False}},
                    "archivedAt": None, "updatedAt": "r"}
        self.api.projects["existing"] = self.row

    def prepare(self, **kwargs):
        return self.client.connect(REPO, "w", "t", approved=True, prepare=True,
                                   adopt_project="existing", mapping=MAPPING, **kwargs)

    def publish_as_pr(self, result):
        self.api.config = base64.b64encode(result.config).decode()
        self.api.head = "merged-pr"

    def test_audit_is_read_only_then_adopt_and_reconnect(self):
        audit = self.client.audit_existing(REPO, "w", "t", "existing")
        self.assertTrue(audit["read_only"])
        self.assertEqual(audit["project"].ref.project, "existing")
        self.assertFalse(self.api.writes)
        original = self.row["description"]
        result = self.prepare()
        self.assertIsInstance(result, PreparedConnection)
        self.assertTrue(self.row["description"].startswith(original))
        self.assertEqual(result.binding.project_id, "existing")
        self.assertEqual(self.api.writes, ["projectUpdate", "documentCreate"])
        self.assertEqual(self.prepare(), result)
        self.assertEqual(self.api.writes, ["projectUpdate", "documentCreate"])
        self.assertIsNone(self.api.config)
        self.publish_as_pr(result)
        self.assertEqual(self.api.client().connect(REPO).binding, result.binding)
        issue = self.api.client().plan(REPO, "Feature", "Acceptance")
        self.assertEqual(issue.state_id, "0")
        with self.assertRaises(HPMError) as err:
            self.api.client().work(REPO, issue.id, issue.revision, state="blocked")
        self.assertEqual(err.exception.kind, Failure.UNSUPPORTED)
        with self.assertRaises(HPMError):
            self.client.work(REPO, issue.id, issue.revision, state="ready",
                             mapping={**MAPPING, "blocked": "5"})
        self.assertEqual(self.client.work(REPO, issue.id, issue.revision, state="ready").state_id, "1")

    def test_existing_documents_and_tasks_survive(self):
        self.api.documents["old"] = {"id": "old", "project": {"id": "existing"}, "title": "Requirements",
                                     "content": "Keep", "updatedAt": "r", "archivedAt": None}
        self.api.issues["old"] = {"id": "old", "project": {"id": "existing"}, "team": {"id": "t"},
                                  "title": "Existing work", "description": "Keep", "state": {"id": "1"},
                                  "assignee": {"id": "other"}, "updatedAt": "r", "archivedAt": None}
        from copy import deepcopy
        doc, task = deepcopy(self.api.documents["old"]), deepcopy(self.api.issues["old"])
        result = self.prepare()
        self.assertEqual(self.api.documents["old"], doc)
        self.assertEqual(self.api.issues["old"], task)
        # Simulate Linear normalizing the bare URL into a Markdown link.
        context = self.api.documents[result.binding.context_document_id]
        context["content"] = context["content"].replace("https://github.com/owner/example",
                                                        "[Repository](https://github.com/owner/example)")
        self.publish_as_pr(result)
        self.assertEqual(self.api.client().context(REPO)["tasks"][0].id, "old")

    def test_adoption_recovery_after_lost_response(self):
        self.api.interrupt = "projectUpdate"
        with self.assertRaises(HPMError):
            self.prepare()
        self.client = self.api.client()
        recovered = self.prepare()
        self.assertEqual(recovered.binding.project_id, "existing")
        self.assertEqual(self.api.writes, ["projectUpdate", "documentCreate"])

    def test_no_approval_or_conflicting_link_no_writes(self):
        for kwargs in ({"prepare": True}, {"approved": True}):
            with self.assertRaises(HPMError):
                self.client.connect(REPO, "w", "t", adopt_project="existing", **kwargs)
        self.row["description"] = "HPM GitHub repository ID 99"
        with self.assertRaises(HPMError):
            self.prepare()
        self.assertFalse(self.api.writes)

    def test_incomplete_team_pagination_and_public_approval(self):
        self.row["teams"]["pageInfo"]["hasNextPage"] = True
        with self.assertRaises(HPMError):
            self.prepare()
        self.row["teams"]["pageInfo"]["hasNextPage"] = False
        self.api.private = False
        with self.assertRaises(HPMError):
            self.prepare()
        self.assertFalse(self.api.writes)

    def test_reserved_context_and_duplicate_links_stop_before_adoption(self):
        self.api.documents["d"] = {"id": "d", "project": {"id": "existing"}, "title": "HPM Context",
                                   "content": "Not HPM", "updatedAt": "r", "archivedAt": None}
        with self.assertRaises(HPMError):
            self.prepare()
        self.api.documents.clear()
        self.api.projects["duplicate"] = {**self.row, "id": "duplicate"}
        with self.assertRaises(HPMError):
            self.prepare()
        self.assertFalse(self.api.writes)


class Upgrade(unittest.TestCase):
    def test_legacy_schema_and_reviewed_mapping_upgrade(self):
        api = Providers()
        client = api.client()
        from dataclasses import replace
        current = client.connect(REPO, "w", "t", name="Example", approved=True, mapping=MAPPING)
        legacy = replace(current.binding, workflow_states=None, protocol_version="0.1")
        api.config = base64.b64encode(legacy.dump()).decode()
        first = client.connect(REPO)
        self.assertIn(b"schema_version: 1", first.binding.dump())
        with self.assertRaises(HPMError):
            client.connect(REPO, mapping=MAPPING)
        api.writes.clear()
        prepared = client.connect(REPO, mapping=MAPPING, prepare=True, approved=True)
        self.assertTrue(prepared.publication_pending)
        self.assertEqual(Binding.load(prepared.config), prepared.binding)
        self.assertEqual(client.connect(REPO).binding, first.binding)
        self.assertFalse(api.writes)

    def test_invalid_mappings(self):
        for mapping in ({"done": "4"}, {**MAPPING, "blocked": "4"},
                        {**MAPPING, "review": "missing"}, {**MAPPING, "done": "5"}):
            api = Providers()
            with self.assertRaises(HPMError):
                api.client().connect(REPO, "w", "t", name="Example", approved=True, mapping=mapping)
            self.assertFalse(api.writes)


if __name__ == "__main__":
    unittest.main()
