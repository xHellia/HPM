"""Linear GraphQL adapter. All query values are variables, never interpolated text."""
from hashlib import sha256
from uuid import UUID

from .contracts import Candidate, ProjectRef, repository_urls
from .http import request
from .model import Document, Failure, HPMError, Task, TaskState, identifier, require

PROJECT = "id name description archivedAt teams(first: 50) { nodes { id } pageInfo { hasNextPage } }"
DOCUMENT = "id project { id } title content updatedAt archivedAt"
ISSUE = "id url project { id } team { id } title description state { id } assignee { id } updatedAt archivedAt"
COMMENT = "id body createdAt archivedAt"

def resource_id(*parts):
    # Linear accepts client-supplied UUIDs in v4 format. Stable IDs make lost replies retryable.
    digest = sha256("\0".join(parts).encode()).digest()
    return str(UUID(bytes=digest[:16], version=4))


def document(row):
    return Document(row["id"], row["project"]["id"], row["title"], row["content"] or "", row["updatedAt"])


def task(row):
    return Task(row["id"], row["project"]["id"], row["team"]["id"], row["title"],
                row["description"] or "", row["state"]["id"], (row["assignee"] or {}).get("id"),
                row["updatedAt"], row.get("url"))


class Linear:
    def __init__(self, key, transport=request):
        require(key, "Connect Linear", Failure.FORBIDDEN)
        self.headers = {"Authorization": key}
        self.transport = transport

    def _query(self, query, **variables):
        result = self.transport("https://api.linear.app/graphql", self.headers,
                                {"query": query, "variables": variables}, "POST")
        if result.get("errors"):
            codes = {err.get("extensions", {}).get("code") for err in result["errors"]}
            kind = Failure.FORBIDDEN if codes & {"FORBIDDEN", "UNAUTHENTICATED"} else Failure.UNAVAILABLE
            require(False, "Linear operation failed. Check access and rediscover before retrying", kind)
        require(result.get("data"), "Missing Linear data", Failure.UNAVAILABLE)
        return result["data"]

    def _pages(self, field, fields, *, parent=None, id=None):
        args = "first: 50, after: $after, includeArchived: true"
        if field == "comments":
            args = ('first: 5, after: $after, orderBy: createdAt, '
                    'filter: {body: {contains: "HPM handoff"}}')
        selection = f"{field}({args}) {{ nodes {{ {fields} }} pageInfo {{ hasNextPage endCursor }} }}"
        variables = {}
        signature = "$after: String"
        if parent:
            signature += ", $id: String!"
            selection = f"{parent}(id: $id) {{ id {selection} }}"
            variables["id"] = identifier(id)
        query = f"query({signature}) {{ {selection} }}"
        seen = set()
        cursors = set()
        after = None
        while True:
            data = self._query(query, after=after, **variables)
            if parent:
                data = data[parent]
                require(data and data["id"] == id, "Invalid Linear parent", Failure.NOT_FOUND)
            page = data[field]
            for row in page["nodes"]:
                require(row["id"] not in seen, "Inconsistent pagination", Failure.UNAVAILABLE)
                seen.add(row["id"])
                yield row
            info = page["pageInfo"]
            if info["hasNextPage"] is False:
                return
            after = info["endCursor"]
            require(after and after not in cursors, "Incomplete Linear pagination", Failure.UNAVAILABLE)
            cursors.add(after)

    def _write(self, entity, action, values, fields, id=None):
        operation = entity + action
        signature = f"$input: {entity.title()}{action}Input!"
        arguments = "input: $input"
        variables = {"input": values}
        if id is not None:
            signature += ", $id: String!"
            arguments += ", id: $id"
            variables["id"] = id
        query = f"mutation({signature}) {{ {operation}({arguments}) {{ success {entity} {{ {fields} }} }} }}"
        result = self._query(query, **variables)[operation]
        require(result["success"] and result[entity], "Unconfirmed Linear mutation", Failure.UNAVAILABLE)
        row = result[entity]
        require(row["id"] == (id or values["id"]), "Unexpected Linear resource ID")
        return row

    def access(self, workspace, team):
        data = self._query("""query($id: String!) {
            organization { id } viewer { id active guest teams(first: 50) { nodes { id } pageInfo { hasNextPage } } }
            team(id: $id) { id archivedAt }
        }""", id=team)
        viewer, selected = data["viewer"], data["team"]
        require(data["organization"]["id"] == workspace and selected and selected["id"] == team,
                "Wrong Linear workspace or team")
        require(viewer["active"] and not viewer["guest"] and not selected["archivedAt"],
                "Linear member access required", Failure.FORBIDDEN)
        require(team in {item["id"] for item in viewer["teams"]["nodes"]},
                "Verify Linear team membership", Failure.FORBIDDEN)
        return identifier(viewer["id"])

    def project(self, workspace, team, project):
        row = self._query(f"query($id: String!) {{ project(id: $id) {{ {PROJECT} }} }}",
                          id=identifier(project))["project"]
        require(row and row["id"] == project, "Project unavailable", Failure.NOT_FOUND)
        return self._candidate(row, workspace, team)

    @staticmethod
    def _candidate(row, workspace, team):
        lines = (row["description"] or "").splitlines()
        links = [line.removeprefix("HPM GitHub repository ID ") for line in lines
                 if line.startswith("HPM GitHub repository ID ")]
        require(len(links) <= 1, "Multiple repository links in a project", Failure.AMBIGUOUS)
        urls = repository_urls(row["description"] or "")
        ref = ProjectRef("linear", workspace, identifier(row["id"]))
        teams = row["teams"]
        require(teams.get("pageInfo", {}).get("hasNextPage") is False,
                "Incomplete project team membership", Failure.UNAVAILABLE)
        eligible = not row["archivedAt"] and team in {item["id"] for item in teams["nodes"]}
        return Candidate(ref, links[0] if links else None, eligible, row["name"], urls,
                         row["description"] or "")

    def projects(self, workspace, team):
        return [self._candidate(row, workspace, team) for row in self._pages("projects", PROJECT)]

    def create_project(self, workspace, team, repo, name):
        candidates = self.projects(workspace, team)
        url = f"https://github.com/{repo.name}"
        require(not any(item.name.casefold() == name.casefold() or item.repository_id == repo.id
                        or any(link.casefold() == url.casefold() for link in item.repository_urls)
                        for item in candidates), "Existing project name or link. Resolve before creating", Failure.AMBIGUOUS)
        row = self._write("project", "Create", {
            "id": resource_id("project", workspace, repo.id), "name": name, "teamIds": [team],
            "description": f"HPM GitHub repository ID {repo.id}\n{url}",
            "useDefaultTemplate": False,
        }, PROJECT)
        return ProjectRef("linear", workspace, row["id"])

    def adopt_project(self, workspace, team, repo, expected):
        require(expected.eligible and expected.ref.workspace == workspace and expected.repository_id is None,
                "Only explicitly selected unbound projects may be adopted")
        current = self.projects(workspace, team)
        require(expected in current, "Project description or scope changed")
        url = f"https://github.com/{repo.name}"
        require(not any(item.ref != expected.ref and (item.repository_id == repo.id
                     or any(link.casefold() == url.casefold() for link in item.repository_urls))
                     for item in current), "Another project links to the repository")
        # Append, never replace existing user text semantically. Linear may normalize Markdown.
        description = expected.description
        separator = "\n\n" if description else ""
        description += separator + f"HPM GitHub repository ID {repo.id}\n{url}"
        self._write("project", "Update", {"description": description}, PROJECT, expected.ref.project)
        return expected.ref

    def documents(self, project):
        rows = self._pages("documents", DOCUMENT, parent="project", id=project)
        documents = []
        for row in rows:
            require(row["project"]["id"] == project, "Unrelated project document")
            if not row["archivedAt"]:
                documents.append(document(row))
        return documents

    def document(self, project, doc_id):
        row = self._query(f"query($id: String!) {{ document(id: $id) {{ {DOCUMENT} }} }}",
                          id=identifier(doc_id))["document"]
        require(row and not row["archivedAt"] and row["id"] == doc_id
                and row["project"]["id"] == project, "Document unavailable in project", Failure.NOT_FOUND)
        return document(row)

    def create_document(self, project, title, content):
        require(not any(doc.title.casefold() == title.casefold() for doc in self.documents(project)),
                "Document already exists")
        result = document(self._write("document", "Create", {
            "id": resource_id("document", project, title.casefold()), "projectId": project,
            "title": title, "content": content,
        }, DOCUMENT))
        require(result.project_id == project and result.title == title, "Unexpected document scope")
        return result

    def update_document(self, expected, content):
        require(self.document(expected.project_id, expected.id) == expected, "Document changed")
        return document(self._write("document", "Update", {"content": content}, DOCUMENT, expected.id))

    def active_headers(self, project, team):
        query = """query($id: String!, $team: ID!) {
            project(id: $id) { id issues(first: 5, orderBy: updatedAt,
                filter: {team: {id: {eq: $team}}, state: {type: {eq: "started"}}}) {
                nodes { id title project { id } team { id } state { id type } updatedAt archivedAt }
                pageInfo { hasNextPage }
            } }
        }"""
        row = self._query(query, id=identifier(project), team=identifier(team))["project"]
        require(row and row["id"] == project, "Wrong project", Failure.NOT_FOUND)
        page = row["issues"]
        more = page["pageInfo"]["hasNextPage"]
        require(len(page["nodes"]) <= 5 and type(more) is bool,
                "Unexpected active work page", Failure.UNAVAILABLE)
        tasks = []
        for item in page["nodes"]:
            require(item["project"]["id"] == project and item["team"]["id"] == team
                    and item["state"]["type"] == "started" and not item["archivedAt"],
                    "Unexpected active task scope")
            tasks.append({"id": item["id"], "title": item["title"],
                          "state_id": item["state"]["id"], "revision": item["updatedAt"]})
        return tasks, more

    def search_task_headers(self, project, term, *, limit=5):
        require(isinstance(term, str) and term.strip() and 1 <= limit <= 5,
                "Provide a bounded task search", Failure.INVALID)
        # Query only title matches scoped to a project. Completed issues remain eligible.
        fields = "id title state { id type } project { id } archivedAt"
        query = ("query($id: String!, $term: String!, $limit: Int!) { project(id: $id) { id "
                 "issues(first: $limit, filter: {title: {containsIgnoreCase: $term}}) "
                 f"{{ nodes {{ {fields} }} }} }} }}")
        row = self._query(query, id=identifier(project), term=term, limit=limit)["project"]
        require(row and row["id"] == project, "Wrong search project", Failure.NOT_FOUND)
        nodes = row["issues"]["nodes"]
        require(len(nodes) <= limit, "Unbounded search response", Failure.UNAVAILABLE)
        result = []
        for item in nodes:
            require(item["project"]["id"] == project, "Unrelated issue")
            if not item["archivedAt"]:
                result.append({"id": item["id"], "title": item["title"],
                               "state_id": item["state"]["id"], "state_type": item["state"]["type"]})
        return result

    def tasks(self, project):
        rows = self._pages("issues", ISSUE, parent="project", id=project)
        result = []
        for row in rows:
            require(row["project"]["id"] == project, "Unrelated issue")
            if not row["archivedAt"]:
                result.append(task(row))
        return result

    def task(self, project, issue):
        row = self._query(f"query($id: String!) {{ issue(id: $id) {{ {ISSUE} }} }}", id=issue)["issue"]
        require(row and not row["archivedAt"] and row["project"] and row["project"]["id"] == project,
                "Issue unavailable in this project", Failure.NOT_FOUND)
        return task(row)

    def states(self, team):
        rows = self._pages("states", "id name type archivedAt", parent="team", id=team)
        return {row["id"]: TaskState(row["name"], row["type"] == "completed")
                for row in rows if not row["archivedAt"] and row["type"] in
                ("triage", "backlog", "unstarted", "started", "completed")}

    def create_task(self, project, team, title, description, state):
        # The caller has made a bounded search. The deterministic key also
        # prevents a blind duplicate on a lost mutation reply.
        key = resource_id("issue", project, title.strip().casefold(), description)
        try:
            result = task(self._write("issue", "Create", {
                "id": key, "projectId": project, "teamId": team,
                "title": title, "description": description, "stateId": state, "useDefaultTemplate": False,
            }, ISSUE))
        except HPMError as error:
            if error.kind not in (Failure.UNAVAILABLE, Failure.CONFLICT):
                raise
            try:
                result = self.task(project, key)
            except HPMError:
                raise error
            require(result.title == title and result.description == description,
                    "Uncertain creation differs")
        require(result.project_id == project and result.team_id == team and result.state_id == state,
                "Unexpected issue scope or state")
        return result

    def update_task(self, expected, state):
        require(self.task(expected.project_id, expected.id) == expected, "Task changed")
        result = task(self._write("issue", "Update", {"stateId": state}, ISSUE, expected.id))
        require(result.project_id == expected.project_id and result.team_id == expected.team_id
                and result.state_id == state, "Unexpected issue scope or state")
        return result

    def handoffs(self, issue, *, latest=False):
        # Linear first + createdAt yields newest first. Continue past drafts.
        result = []
        for row in self._pages("comments", COMMENT, parent="issue", id=issue):
            if row["archivedAt"] or row["body"].splitlines()[:1] != ["## HPM handoff"]:
                continue
            result.append(row)
            if latest:
                break
        return result

    def append(self, expected, evidence):
        body = evidence.render(expected)
        recent = self.handoffs(expected.id, latest=True)
        previous = recent[0] if recent else None
        require(self.task(expected.project_id, expected.id) == expected, "Task changed")
        if previous and previous["body"] == body:
            return previous["id"]
        # A new event follows the previous one. A lost reply can be retried
        # against the same predecessor without confusing A -> B -> A with A.
        key = resource_id("handoff", expected.id, previous["id"] if previous else "", body)
        row = self._write("comment", "Create",
                          {"id": key, "issueId": expected.id, "body": body}, COMMENT)
        require(row["body"] == body and not row["archivedAt"],
                "Handoff changed during publication. Inspect before retrying")
        return row["id"]
