"""Exercise the real adapters against disposable, in-memory provider responses."""
import base64
from copy import deepcopy
import re
import unittest

from core.contracts import Candidate, ProjectRef, State, resolve
from core.github import GitHub, remote_name
from core.linear import Linear
from core.model import Binding, Failure, Handoff, HPMError
from core.workflow import STATES, Workflow

REPO = "owner/example"


class Providers:
    def __init__(self):
        self.config = None
        self.head = "first"
        self.private = True
        self.writable = True
        self.truncated = False
        self.projects = {}
        self.documents = {}
        self.issues = {}
        self.comments = {}
        self.writes = []
        self.interrupt = None
        self.denied = False
        self.broken_page = False

    def write(self, operation):
        self.writes.append(operation)
        if self.interrupt == operation:
            self.interrupt = None
            raise HPMError(Failure.UNAVAILABLE, "Lost response")

    def github(self, url, headers, data, method):
        path = url.removeprefix("https://api.github.com/repos/" + REPO)
        if not path:
            return {"id": 42, "full_name": REPO, "private": self.private, "archived": False,
                    "default_branch": "main", "permissions": {"push": self.writable}}
        if path == "/commits/main":
            return {"sha": self.head, "commit": {"tree": {"sha": "root"}}}
        if path.startswith("/git/trees/"):
            tree = []
            if self.config and path.endswith("root"):
                tree = [{"path": ".hpm", "type": "tree", "sha": "dir"}]
            if path.endswith("dir"):
                tree = [{"path": "project.yaml", "type": "blob", "mode": "100644", "sha": "blob"}]
            return {"truncated": self.truncated, "tree": tree}
        if path == "/git/blobs/blob":
            return {"encoding": "base64", "sha": "blob", "content": self.config}
        if path == "/contents/.hpm/project.yaml" and method == "PUT":
            assert self.config is None and data["branch"] == "main"
            self.config = data["content"]
            self.head = "published"
            self.write("publish")
            return {"commit": {"sha": self.head}}
        raise AssertionError(path)

    def linear(self, url, headers, data, method):
        query = data["query"]
        variables = data["variables"]
        key = variables.get("id")
        if "viewer" in query:
            team = {"id": "t", "archivedAt": None}
            result = {"organization": {"id": "w"}, "team": team,
                      "viewer": {"id": "actor", "active": True, "guest": False,
                                 "teams": {"nodes": [team]}}}
        elif query.startswith("mutation"):
            operation = re.search(r"\{ (\w+)\(", query)[1]
            result = self.mutate(operation, variables["input"], key)
        elif "team" in variables and "orderBy: updatedAt" in query:
            rows = [r for r in self.rows("issues", key)
                    if r["team"]["id"] == variables["team"] and not r["archivedAt"]
                    and r["state"]["id"] in ("2", "3", "5")]
            rows.sort(key=lambda row: row["updatedAt"], reverse=True)
            page = deepcopy(rows[:5])
            for r in page:
                r["state"]["type"] = "started"
            result = {"project": {"id": key, "issues": {"nodes": page, "pageInfo": {"hasNextPage": len(rows) > 5}}}}
        elif "term" in variables:
            rows = [r for r in self.rows("issues", key)
                    if variables["term"].casefold() in r["title"].casefold()]
            rows = deepcopy(rows[:variables["limit"]])
            for r in rows:
                r["state"]["type"] = "completed" if r["state"]["id"] == "4" else "started"
            result = {"project": {"id": key, "issues": {"nodes": rows}}}
        elif "after:" in query:
            field = re.search(r"(\w+)\(first:", query)[1]
            parent = {"issues": "project", "documents": "project", "states": "team", "comments": "issue"}.get(field)
            rows = self.rows(field, key)
            if field == "comments" and "orderBy: createdAt" in query:
                rows.sort(key=lambda row: row["createdAt"], reverse=True)
            start = int(variables["after"] or 0)
            more = start + 1 < len(rows) or self.broken_page
            page = {"nodes": rows[start:start + 1], "pageInfo": {
                "hasNextPage": more, "endCursor": "1" if self.broken_page else str(start + 1)}}
            result = {field: page}
            if parent:
                result = {parent: {"id": key, **result}}
        elif "document(id:" in query:
            result = {"document": self.documents.get(key)}
        elif "project(id:" in query:
            result = {"project": self.projects.get(key)}
        else:
            result = {"issue": self.issues.get(key)}
        response = {"data": deepcopy(result)}
        if self.denied:
            response["errors"] = [{"extensions": {"code": "FORBIDDEN"}}]
        return response

    def rows(self, field, key):
        if field == "states":
            return [{"id": str(i), "name": name, "archivedAt": None,
                     "type": "completed" if name == "done" else "started"} for i, name in enumerate(STATES)]
        values = getattr(self, field).values()
        if field == "projects":
            return list(values)
        scope = "issue" if field == "comments" else "project"
        return [row for row in values if row[scope]["id"] == key]

    def mutate(self, operation, values, key):
        entity = operation.removesuffix("Create").removesuffix("Update")
        records = getattr(self, entity + "s")
        if key:
            row = records[key]
            row["updatedAt"] += "x"
        else:
            key = values["id"]
            assert key not in records
            row = records[key] = {"id": key, "updatedAt": "r", "archivedAt": None}
        if entity == "project":
            if "name" in values:
                row.update(name=values["name"], teams={"nodes": [{"id": "t"}],
                                                      "pageInfo": {"hasNextPage": False}})
            row["description"] = values["description"]
        elif entity == "comment":
            row.update(body=values["body"], issue={"id": values["issueId"]}, createdAt=f"2026-01-01T00:00:{len(records):02d}Z")
        elif entity == "document":
            if "title" in values:
                row.update(title=values["title"], project={"id": values["projectId"]})
            row.update(content=values["content"])
        elif entity == "issue":
            if "title" in values:
                row.update(title=values["title"], description=values["description"], assignee=None,
                           url=f"https://linear.app/example/issue/{key}",
                           team={"id": values["teamId"]}, project={"id": values["projectId"]})
            row["state"] = {"id": values["stateId"]}
        self.write(operation)
        return {operation: {"success": True, entity: row}}

    def client(self):
        return Workflow(GitHub("test", self.github), Linear("test", self.linear))


class Pilot(unittest.TestCase):
    def setUp(self):
        self.api = Providers()
        self.client = self.api.client()

    def bootstrap(self, **options):
        return self.client.connect(REPO, "w", "t", name="Example", approved=True,
                                   mapping=dict(zip(STATES, map(str, range(6)))), **options)

    def test_repeat_and_fresh_client(self):
        first = self.bootstrap()
        second = self.api.client().connect(REPO)
        self.assertEqual(first.binding, second.binding)
        self.assertEqual(first.commit, "published")
        self.assertIsNone(second.commit)
        self.assertEqual(self.api.writes, ["projectCreate", "documentCreate", "publish"])

    def test_resume_after_each_lost_response(self):
        for stage in ("projectCreate", "documentCreate", "publish"):
            with self.subTest(stage=stage):
                self.setUp()
                self.api.interrupt = stage
                with self.assertRaises(HPMError):
                    self.bootstrap()
                self.client = self.api.client()
                self.bootstrap()
                self.assertEqual(self.api.writes, ["projectCreate", "documentCreate", "publish"])

    def test_public_requires_separate_approval(self):
        self.api.private = False
        with self.assertRaises(HPMError) as error:
            self.bootstrap()
        self.assertEqual(error.exception.kind, Failure.APPROVAL)
        self.assertFalse(self.api.writes)
        self.bootstrap(public_approved=True)

    def test_partial_reads_and_permissions_fail_closed(self):
        for condition in ("denied", "truncated", "broken_page", "writable"):
            with self.subTest(condition=condition):
                self.setUp()
                setattr(self.api, condition, condition != "writable")
                with self.assertRaises(HPMError):
                    self.bootstrap()
                self.assertFalse(self.api.writes)

    def test_workspace_and_missing_approval(self):
        with self.assertRaises(HPMError):
            self.client.connect(REPO, "w", "t")
        with self.assertRaises(HPMError):
            self.client.connect(REPO, "other", "t", approved=True, name="Example",
                                mapping=dict(zip(STATES, map(str, range(6)))))
        self.assertFalse(self.api.writes)

    def test_second_page_duplicate_blocks_writes(self):
        binding = self.bootstrap().binding
        self.api.writes.clear()
        other = deepcopy(self.api.projects[binding.project_id])
        other["id"] = "other"
        self.api.projects["other"] = other
        with self.assertRaises(HPMError) as error:
            self.client.connect(REPO)
        self.assertEqual(error.exception.kind, Failure.AMBIGUOUS)
        self.assertFalse(self.api.writes)

    def test_tampered_context_and_archived_project(self):
        binding = self.bootstrap().binding
        self.api.writes.clear()
        index = self.api.documents[binding.context_document_id]
        index["content"] = "Other repository"
        with self.assertRaises(HPMError):
            self.bootstrap()
        index["archivedAt"] = "now"
        with self.assertRaises(HPMError):
            self.bootstrap()
        self.api.projects[binding.project_id]["archivedAt"] = "now"
        with self.assertRaises(HPMError):
            self.bootstrap()
        self.assertFalse(self.api.writes)

    def test_plan_decision_handoff_and_recovery(self):
        self.bootstrap()
        task = self.client.plan(REPO, "Feature", "Acceptance criteria")
        self.assertEqual(task, self.client.plan(REPO, "Feature", "Acceptance criteria"))
        decision = self.client.decision(REPO, "Decision", "Rationale")
        updated = self.client.decision(REPO, "Decision", "Updated", revision=decision.revision)
        with self.assertRaises(HPMError):
            self.client.decision(REPO, "Decision", "Stale", revision=decision.revision)
        evidence = Handoff("Diff", "Test passed", "None", "commit", "None", "None", "Review", "Pending")
        comment = self.client.work(REPO, task.id, task.revision, handoff=evidence)
        self.assertEqual(comment, self.client.work(REPO, task.id, task.revision, handoff=evidence))
        reviewed = self.client.work(REPO, task.id, task.revision, state="review")
        other = self.api.client()
        context = other.context(REPO)
        self.assertEqual(context["documents"], [{"id": updated.id, "title": updated.title, "revision": updated.revision}])
        self.assertIn(updated, other.linear.documents(updated.project_id))
        self.assertEqual(context["tasks"], [reviewed])
        self.assertEqual(other.context(REPO, brief=True)["tasks"],
                         [{"id": reviewed.id, "title": reviewed.title,
                           "state_id": reviewed.state_id, "revision": reviewed.revision}])
        self.assertEqual(other.linear.handoffs(task.id)[0]["body"], evidence.render(task))
        self.assertEqual(len(self.api.comments), 1)
        with self.assertRaises(HPMError):
            other.work(REPO, task.id, reviewed.revision, state="done")
        with self.assertRaises(HPMError):
            other.work(REPO, task.id, task.revision, state="blocked")
        self.api.issues[task.id]["assignee"] = {"id": "someone-else"}
        with self.assertRaises(HPMError):
            other.work(REPO, task.id, reviewed.revision, state="blocked")

    def test_mapping_and_task_conflicts(self):
        self.bootstrap()
        mapping = dict(zip(STATES, map(str, range(6))))
        task = self.client.plan(REPO, "One", "Acceptance", mapping=mapping)
        with self.assertRaises(HPMError):
            self.client.plan(REPO, "One", "Different acceptance")
        with self.assertRaises(HPMError):
            self.client.work(REPO, task.id, task.revision, state="ready", mapping={})
        self.assertEqual(self.client.work(REPO, task.id, task.revision, state="ready",
                                          mapping=mapping).state_id, "1")

    def test_mapping_cannot_bypass_acceptance(self):
        self.bootstrap()
        task = self.client.plan(REPO, "One", "Acceptance")
        mapping = dict(zip(STATES, map(str, range(6))))
        mapping["blocked"], mapping["done"] = mapping["done"], mapping["blocked"]
        with self.assertRaises(HPMError):
            self.client.work(REPO, task.id, task.revision, state="blocked", mapping=mapping)
        self.assertNotIn("issueUpdate", self.api.writes)
        result = self.client.work(REPO, task.id, task.revision, state="done", accepted=True)
        self.assertEqual(result.state_id, "4")

    def test_unlinked_project_is_not_adopted_by_name(self):
        self.api.projects["other"] = {"id": "other", "name": "Example", "description": "",
                                      "teams": {"nodes": [{"id": "t"}], "pageInfo": {"hasNextPage": False}}, "archivedAt": None}
        with self.assertRaises(HPMError) as error:
            self.bootstrap()
        self.assertEqual(error.exception.kind, Failure.AMBIGUOUS)
        self.assertFalse(self.api.writes)

    def test_url_without_native_id_prevents_duplicate(self):
        self.api.projects["other"] = {"id": "other", "name": "Different", "description": "https://github.com/" + REPO,
                                      "teams": {"nodes": [{"id": "t"}], "pageInfo": {"hasNextPage": False}}, "archivedAt": None}
        with self.assertRaises(HPMError) as error:
            self.bootstrap()
        self.assertEqual(error.exception.kind, Failure.CONFLICT)
        self.assertFalse(self.api.writes)

    def test_repository_id_change_and_stale_publication(self):
        github = self.client.repository
        expected = github.read(REPO)
        self.api.head = "changed"
        config = Binding("Example", "w", "t", "p", "d", REPO, "42").dump()
        with self.assertRaises(HPMError):
            github.publish(expected, config)
        self.api.config = base64.b64encode(config.replace(b"42", b"43")).decode()
        with self.assertRaises(HPMError):
            self.client.connect(REPO)
        self.assertFalse(self.api.writes)


class ContractTests(unittest.TestCase):
    def test_conflicting_records(self):
        ref = ProjectRef("linear", "w", "p")
        self.assertEqual(resolve("42", [Candidate(ref, "42"), Candidate(ref, "43")]).state, State.CONFLICT)

    def test_strict_configuration(self):
        expected = Binding("Example", "w", "t", "p", "d", REPO, "42")
        config = expected.dump()
        self.assertEqual(Binding.load(config), expected)
        for invalid in (config + b"token: secret\n", config + b"schema_version: 1\n",
                        config.replace(b"linear", b"local"), config.replace(b"0.1", b"0.2"),
                        b"invalid", b"project: &a {self: *a}"):
            with self.assertRaises(HPMError):
                Binding.load(invalid)

    def test_remote_parsing(self):
        self.assertEqual(remote_name("git@github.com:owner/example.git"), REPO)
        self.assertEqual(remote_name("https://github.com/owner/example"), REPO)
        with self.assertRaises(HPMError):
            remote_name("https://github.com.example.org/owner/example")
