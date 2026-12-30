"""HPM 0.5.1 regression tests using in-memory responses only."""
import base64
from dataclasses import replace
import json
import unittest
from unittest.mock import patch

from core.__main__ import execute, parser
from core.model import Handoff, HPMError
from test_pilot import Providers, REPO
from test_governance import MAPPING


class Patch(unittest.TestCase):
    def setUp(self):
        self.api = Providers()
        self.client = self.api.client()
        self.binding = self.client.connect(REPO, "w", "t", name="Example", approved=True,
                                           mapping=MAPPING).binding
        self.doc = self.api.documents[self.binding.context_document_id]
        self.task = self.client.plan(REPO, "Feature", "Acceptance")
        self.api.writes.clear()

    def send(self, value):
        evidence = Handoff(value, "passed", "none", "local", "changes", "none", "review", "pending")
        return self.client.work(REPO, self.task.id, self.task.revision, handoff=evidence)

    def cli(self, *args):
        return execute(parser().parse_args(["--repo", REPO, *args]), self.client)

    def test_new_event_after_prior_result_and_draft(self):
        a = self.send("A")
        self.send("B")
        last = self.send("A")
        self.assertNotEqual(a, last)
        self.assertEqual(self.send("A"), last)
        self.assertEqual(len(self.api.comments), 3)
        self.api.mutate("commentCreate", {"id": "draft", "issueId": self.task.id,
                                         "body": "## HPM handoff notes — draft"}, None)
        latest = self.cli("task", self.task.id, "--latest")["handoffs"]
        self.assertEqual([c["id"] for c in latest], [last])
        self.assertIn(self.task.id, latest[0]["body"])

    def test_lost_reply_and_edited_comment(self):
        self.api.interrupt = "commentCreate"
        with self.assertRaises(HPMError):
            self.send("A")
        old = self.send("A")
        self.assertEqual(len(self.api.comments), 1)
        self.api.comments[old]["body"] = "## HPM handoff\n\nManual correction"
        self.assertNotEqual(self.send("A"), old)
        self.assertIn("Manual correction", self.api.comments[old]["body"])

    def test_changed_task_revision_records_fresh_evidence(self):
        old = self.send("A")
        self.api.issues[self.task.id]["updatedAt"] = "new"
        self.task = replace(self.task, revision="new")
        self.assertNotEqual(self.send("A"), old)

    def test_sync_rejects_future_unknown_and_conflicting_headings(self):
        self.client.sync_cloud(REPO, write=True)
        content = self.doc["content"]
        self.api.writes.clear()
        for before, after in [('"0.5"', '"0.6"'), ('"0.5"', '"unknown"'),
                              ("## HPM cloud binding", "## HPM Cloud Binding"),
                              ("## HPM cloud binding", "### HPM cloud binding"),
                              ("## HPM cloud binding", "## HPM Cloud Binding\n## HPM cloud binding")]:
            with self.subTest(after=after), self.assertRaises(HPMError):
                self.doc["content"] = content.replace(before, after)
                self.client.sync_cloud(REPO, write=True)
        self.assertFalse(self.api.writes)

    def test_no_state_poll_except_when_projection_changes(self):
        self.client.sync_cloud(REPO, write=True)
        with patch.object(self.client.linear, "states", side_effect=AssertionError("unneeded poll")):
            self.assertFalse(self.client.sync_cloud(REPO, write=True)["changed"])
        for bad in ("missing", "5"):
            invalid = replace(self.binding, workflow_states={**MAPPING, "done": bad})
            self.api.config = base64.b64encode(invalid.dump()).decode()
            with self.assertRaises(HPMError):
                self.client.sync_cloud(REPO, write=True)
        self.assertEqual(self.api.writes, ["documentUpdate"])

    def test_new_connection_requires_map_before_writes(self):
        api = Providers()
        with self.assertRaisesRegex(HPMError, "mapping"):
            api.client().connect(REPO, "w", "t", name="Example", approved=True)
        self.assertFalse(api.writes)

    def test_closed_conflict_and_linked_regression(self):
        self.api.issues[self.task.id]["state"]["id"] = "4"
        with self.assertRaisesRegex(HPMError, self.task.id):
            self.client.plan(REPO, "Feature", "Acceptance")
        with self.assertRaisesRegex(HPMError, "Completed"):
            self.client.work(REPO, self.task.id, self.task.revision, state="in progress")
        self.assertFalse(self.api.writes)
        for _ in range(2):
            new = self.client.plan(REPO, "Regression in feature", "Acceptance", regression_of=self.task.id)
            self.assertIn(self.task.url, new.description)
        self.assertEqual(self.api.writes, ["issueCreate"])
        self.assertEqual(self.api.issues[self.task.id]["state"]["id"], "4")

    def test_active_preferred_over_closed_and_verify_scope(self):
        self.api.issues[self.task.id]["state"]["id"] = "4"
        self.api.mutate("issueCreate", {"id": "active", "projectId": self.task.project_id, "teamId": "t",
                        "title": "Feature", "description": "Acceptance", "stateId": "2"}, None)
        self.assertEqual(self.client.plan(REPO, "Feature", "Acceptance").id, "active")
        with self.assertRaisesRegex(HPMError, "active"):
            self.client.plan(REPO, "Feat", "Acceptance")
        self.api.issues["active"]["team"]["id"] = "other"
        with self.assertRaises(HPMError):
            self.cli("task", "active", "--latest")

    def test_brief_is_bounded_without_inventories_or_old_comment_pages(self):
        self.send("A")
        self.send("B")
        api = self.client.linear
        with patch.object(api, "projects", side_effect=AssertionError("projects")), \
             patch.object(api, "documents", side_effect=AssertionError("documents")), \
             patch.object(api, "tasks", side_effect=AssertionError("all issues")), \
             patch.object(api, "_query", wraps=api._query) as trace:
            self.cli("task", self.task.id, "--latest")
            self.assertEqual(sum("comments(first" in c.args[0] for c in trace.call_args_list), 1)
            for total in (50, 5000):
                for i in range(len(self.api.issues), total):
                    self.api.mutate("issueCreate", {"id": f"issue-{i:04d}", "projectId": self.task.project_id,
                                    "teamId": "t", "title": "Other", "description": "Notes", "stateId": "2"}, None)
                trace.reset_mock()
                brief = self.cli("context", "--brief")
                self.assertEqual(len(brief["tasks"]), 5)
                self.assertTrue(brief["has_more"])
                self.assertLess(len(json.dumps(brief, default=vars)), 2500)
                self.assertEqual(sum("issues(first" in c.args[0] for c in trace.call_args_list), 1)
                self.assertEqual(self.client.plan(REPO, "Feature", "Acceptance"), self.task)
