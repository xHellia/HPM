"""Document-only review against disposable Linear responses."""
import unittest
from unittest.mock import patch

from core.__main__ import execute, parser
from core.context_audit import inspect_document
from core.model import Document, HPMError
from test_pilot import Providers, REPO
from test_governance import MAPPING


class ContextAudit(unittest.TestCase):
    def setUp(self):
        self.api = Providers()
        self.client = self.api.client()
        self.binding = self.client.connect(REPO, "w", "t", name="Sample", approved=True, mapping=MAPPING).binding
        self.id = self.binding.context_document_id
        self.index = self.api.documents[self.id]
        self.client.sync_cloud(REPO, write=True)
        self.api.writes.clear()

    def cli(self, *args):
        return execute(parser().parse_args(["--repo", REPO, *args]), self.client)

    def preview(self, key):
        return self.cli("audit-context", "--document", key)["documents"][0]

    def apply(self, key, review):
        return self.cli("clean-context", "--document", key, "--reviewed", review, "--write")["applied"]

    def seed(self, key, title, content):
        self.api.documents[key] = dict(self.index, id=key, title=title, content=content)

    def test_new_index_and_no_implicit_audit(self):
        body = self.index["content"]
        for token in ("## HPM clients", "Cloud ChatGPT", "Local Codex", "## HPM cloud binding"):
            self.assertEqual(body.count(token), 1)
        self.assertNotIn("HPM 0.", body)
        with patch.object(self.client.linear, "documents", side_effect=AssertionError("inventory")):
            self.cli("context", "--brief")
            self.cli("sync-cloud", "--write")
        self.assertFalse(self.api.writes)
        self.assertEqual(self.cli("audit-context")["documents"], [])

    def test_report_only_preserves_history_and_does_not_read_issues(self):
        self.seed("ideas", "Ideas", "## Идеи в HPM 0.2\r\nDetails\r\n## История\r\n### Идеи в HPM 0.1")
        self.seed("rules", "Rules", "[Engineering Governance 0.1.0 · HPM 0.4](<https://example.org>)")
        self.seed("past", "Migration history", "## Ideas in HPM 0.3")
        with patch.object(self.client.linear, "tasks", side_effect=AssertionError("issues")):
            report = self.cli("audit-context")
        self.assertEqual(report["scanned"], 4)
        self.assertNotIn("diff", str(report))
        self.assertNotIn("review_sha256", self.preview("past"))
        self.assertFalse(self.api.writes)
        with patch.object(self.client.linear, "documents", side_effect=AssertionError("inventory")):
            preview = self.preview("ideas")
            self.assertIn("+## Работа с идеями", preview["diff"])
            self.assertTrue(self.apply("ideas", preview["review_sha256"]))
            self.assertFalse(self.apply("ideas", preview["review_sha256"]))
        self.assertEqual(self.api.documents["ideas"]["content"],
                         "## Работа с идеями\r\nDetails\r\n## История\r\n### Идеи в HPM 0.1")
        self.assertEqual(self.api.writes, ["documentUpdate"])
        self.assertTrue(self.apply("rules", self.preview("rules")["review_sha256"]))
        self.assertEqual(self.api.documents["rules"]["content"],
                         "[Engineering Governance 0.1.0](<https://example.org>)")

    def test_review_specific_to_doc_and_revision(self):
        for key in ("one", "two"):
            self.seed(key, "Ideas", "## Ideas in HPM 0.2")
        digest = self.preview("one")["review_sha256"]
        with self.assertRaises(HPMError):
            self.apply("two", digest)
        self.api.documents["one"]["updatedAt"] = "later"
        with self.assertRaises(HPMError):
            self.apply("one", digest)
        self.assertFalse(self.api.writes)

    def test_legacy_context_is_scoped_and_binding_preserved(self):
        initial = self.index["content"]
        before, _, tail = initial.partition("## HPM clients")
        binding = tail[tail.index("## HPM cloud binding"):]
        note = "При первом подключении или потере контекста используй [Project Bootstrap](url). Дальше проверь задачу."
        self.index["content"] = before + note + "\n\n" + binding
        preview = self.preview(self.id)
        self.assertTrue(self.apply(self.id, preview["review_sha256"]))
        result = self.index["content"]
        self.assertTrue(result.endswith(binding))
        self.assertIn("Локальному Codex", result)
        self.assertIn("[Project Bootstrap](url). Дальше проверь задачу.", result)
        self.assertEqual(result.count("## HPM clients"), 1)
        self.assertFalse(self.cli("audit-context")["documents"])

    def test_fenced_and_unrecognized_content_untouched(self):
        sample = "```md\n## Ideas in HPM 0.2\n```\nUse HPM 0.5.2\n## App release 0.2"
        findings, result = inspect_document(Document("id", "p", "Rules", sample, "v"))
        self.assertEqual(result, sample)
        self.assertEqual(findings, [{"line": 4, "kind": "version-reference"}])

    def test_no_write_when_projection_is_stale(self):
        self.seed("ideas", "Ideas", "## Ideas in HPM 0.2")
        self.index["content"] = self.index["content"].split("## HPM cloud binding")[0]
        preview = self.preview("ideas")
        with self.assertRaises(HPMError):
            self.apply("ideas", preview["review_sha256"])
        self.assertFalse(self.api.writes)
