"""Check targeted cloud projection and bounded native task creation."""
import unittest
from unittest.mock import patch

from core.model import HPMError
from test_governance import MAPPING
from test_pilot import Providers, REPO


class CloudProjection(unittest.TestCase):
    def test_sync_and_repeat(self):
        api = Providers()
        client = api.client()
        binding = client.connect(REPO, "w", "t", name="Example", approved=True,
                                 mapping=MAPPING).binding
        row = api.documents[binding.context_document_id]
        original = row["content"]
        with patch.object(client.linear, "projects", side_effect=AssertionError("full project list")), \
             patch.object(client.linear, "documents", side_effect=AssertionError("full document list")):
            self.assertTrue(client.sync_cloud(REPO)["changed"])
            self.assertTrue(client.sync_cloud(REPO, write=True)["applied"])
            self.assertFalse(client.sync_cloud(REPO, write=True)["changed"])
        self.assertTrue(row["content"].startswith(original))
        self.assertEqual(row["content"].count("## HPM cloud binding"), 1)
        self.assertIn(binding.context_document_id, row["content"])

    def test_scoped_creation_recovers_lost_reply(self):
        api = Providers()
        client = api.client()
        client.connect(REPO, "w", "t", name="Example", approved=True, mapping=MAPPING)
        api.interrupt = "issueCreate"
        with patch.object(client.linear, "tasks", side_effect=AssertionError("full issue list")):
            created = client.plan(REPO, "Feature", "Acceptance")
            self.assertEqual(client.plan(REPO, "Feature", "Acceptance"), created)
        self.assertEqual(len(api.issues), 1)
