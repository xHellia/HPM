"""GitHub.com default-branch bindings. Only create an absent configuration."""
import base64
from urllib.parse import quote

from .http import request
from .model import Binding, Failure, Repository, identifier, require, repository_name

PATH = ".hpm/project.yaml"


def remote_name(remote):
    for prefix in ("https://github.com/", "git@github.com:", "ssh://git@github.com/"):
        if remote.startswith(prefix):
            return repository_name(remote[len(prefix):].rstrip("/").removesuffix(".git"))
    require(False, "Select a github.com repository explicitly", Failure.UNSUPPORTED)


class GitHub:
    def __init__(self, token, transport=request):
        require(token, "Connect GitHub", Failure.FORBIDDEN)
        self.headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                        "X-GitHub-Api-Version": "2022-11-28"}
        self.transport = transport

    def _call(self, path, payload=None):
        return self.transport("https://api.github.com/repos/" + path, self.headers, payload,
                              "GET" if payload is None else "PUT")

    def read(self, name):
        name = repository_name(name)
        meta = self._call(name)
        canonical = repository_name(meta["full_name"])
        require(canonical.casefold() == name.casefold(), "Repository renamed or redirected")
        require(type(meta["private"]) is bool and type(meta["archived"]) is bool
                and type(meta["id"]) is int and meta["id"] > 0, "Incomplete repository metadata", Failure.UNAVAILABLE)
        branch = meta["default_branch"]
        head = self._call(f"{name}/commits/{quote(branch, safe='')}")
        revision = identifier(head["sha"])
        tree = identifier(head["commit"]["tree"]["sha"])
        config = None
        # A 404 can hide an access failure. Prove absence from complete trees.
        for part in PATH.split("/"):
            page = self._call(f"{name}/git/trees/{tree}")
            require(page.get("truncated") is False, "Incomplete repository tree", Failure.UNAVAILABLE)
            matches = [entry for entry in page["tree"] if entry["path"].casefold() == part.casefold()]
            if not matches:
                break
            entry = matches[0]
            require(len(matches) == 1 and entry["path"] == part, "Ambiguous configuration path")
            tree = identifier(entry["sha"])
            if part == ".hpm":
                require(entry["type"] == "tree", "Expected .hpm directory")
            else:
                require(entry["mode"] == "100644" and entry["type"] == "blob", "Expected regular file")
                blob = self._call(f"{name}/git/blobs/{tree}")
                require(blob["encoding"] == "base64" and blob["sha"] == tree,
                        "Unexpected configuration blob", Failure.UNAVAILABLE)
                encoded = "".join(blob["content"].split())
                require(len(encoded) <= 21848, "Oversized configuration", Failure.INVALID)
                try:
                    config = base64.b64decode(encoded, validate=True)
                except ValueError:
                    require(False, "Invalid configuration blob", Failure.INVALID)
        writable = meta.get("permissions", {}).get("push") is True and not meta["archived"]
        return Repository(canonical, str(meta["id"]), branch, revision, meta["private"], writable, config)

    def publish(self, expected, config):
        binding = Binding.load(config)
        require(binding.repository == expected.name and binding.repository_id == expected.id,
                "Binding targets a different repository")
        require(expected.config is None, "Existing configuration requires explicit review")
        require(expected.writable, "GitHub write access required", Failure.FORBIDDEN)
        require(self.read(expected.name) == expected, "Repository changed before publication")
        result = self._call(f"{expected.name}/contents/{PATH}", {
            "branch": expected.branch, "message": "Add HPM project binding",
            "content": base64.b64encode(config).decode("ascii"),
        })
        return identifier(result["commit"]["sha"])
