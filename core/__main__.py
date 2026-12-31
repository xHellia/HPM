"""Local CLI. Authentication is process-local and input documents are read from stdin."""
import argparse
from dataclasses import asdict
import json
import os
import subprocess
import sys

from .github import GitHub, remote_name
from .linear import Linear
from .model import Failure, Handoff, HPMError, identifier, require
from .workflow import PreparedConnection, STATES, Workflow
from . import context_audit, instructions, upgrade


def parser():
    cli = argparse.ArgumentParser(prog="python -m core")
    cli.add_argument("--repo", help="owner/repository, defaults to the local Git origin")
    commands = cli.add_subparsers(dest="command", required=True)
    connect = commands.add_parser("connect", help="verify a published binding or bootstrap with approval")
    connect.add_argument("--workspace")
    connect.add_argument("--team")
    connect.add_argument("--name")
    connect.add_argument("--approve", action="store_true", help="authorize Linear creation and GitHub publication")
    connect.add_argument("--approve-public", action="store_true", help="authorize disclosure of Linear IDs")
    connect.add_argument("--prepare", action="store_true", help="prepare binding for review/PR; do not publish")
    connect.add_argument("--adopt-project", help="explicit existing Linear project ID (requires --prepare)")
    connect.add_argument("--mapping", help="JSON object: native workflow IDs")
    audit = commands.add_parser("audit-existing", help="read-only inventory of an explicitly selected project")
    for key in ("workspace", "team", "project"):
        audit.add_argument("--" + key, required=True)
    generate = commands.add_parser("instructions", help="preview or generate project-owned agent entry points")
    generate.add_argument("--project-dir", required=True)
    generate.add_argument("--client", choices=instructions.TARGETS, action="append")
    generate.add_argument("--binding-stdin", action="store_true", help="read proposed YAML for an absent binding")
    generate.add_argument("--diff", action="store_true", help="include full local instruction diff")
    generate.add_argument("--write", action="store_true", help="apply the previewed local files")
    for name in ("reconcile", "upgrade"):
        review = commands.add_parser(name, help="offline instruction inventory" if name == "reconcile"
                                     else "preview or apply a local HPM 0.5 update")
        review.add_argument("--project-dir", required=True)
        review.add_argument("--source", action="append", default=[], help="extra project-relative Markdown path")
        if name == "upgrade":
            review.add_argument("--diff", action="store_true")
            review.add_argument("--write", action="store_true", help="apply locally after review")
            review.add_argument("--reviewed", help="review_sha256 from the exact preview")
    audit = commands.add_parser("audit-context", help="explicit read-only Linear document audit")
    audit.add_argument("--document", help="preview one verified Linear document with an exact diff")
    clean = commands.add_parser("clean-context", help="apply one approved Linear document preview")
    clean.add_argument("--document", required=True)
    clean.add_argument("--reviewed", required=True, help="digest of the exact approved preview")
    clean.add_argument("--write", action="store_true", required=True)
    sync = commands.add_parser("sync-cloud", help="preview or update the published Linear HPM Context binding")
    sync.add_argument("--write", action="store_true")
    commands.add_parser("context").add_argument(
        "--brief", action="store_true", help="show at most five recently updated active tasks and the context index")
    commands.add_parser("states")
    commands.add_parser("document").add_argument("id")
    read = commands.add_parser("task")
    read.add_argument("issue")
    read.add_argument("--latest", action="store_true", help="return only the newest HPM handoff")
    for action in ("plan", "decision", "transition", "handoff"):
        command = commands.add_parser(action)
        command.add_argument("--write", action="store_true", required=True)
        if action in ("plan", "decision"):
            command.add_argument("title")
        else:
            command.add_argument("issue")
        if action == "plan":
            command.add_argument("--regression-of", help="reference a completed task in the same project and team")
        if action != "plan":
            command.add_argument("--revision", required=action != "decision")
        if action in ("plan", "transition"):
            command.add_argument("--mapping", help="JSON object mapping logical states to native IDs")
        if action == "transition":
            command.add_argument("state", choices=STATES)
            command.add_argument("--accepted", action="store_true")
    return cli


def origin():
    result = subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True, text=True)
    require(result.returncode == 0, "Specify --repo or a GitHub origin", Failure.UNAVAILABLE)
    return remote_name(result.stdout.strip())


def execute(args, workflow=None):
    if args.command == "reconcile":
        return upgrade.run(args.project_dir, args.source)
    if args.command == "upgrade":
        require(args.repo, "Pass --repo owner/repository before upgrade", Failure.INVALID)
        return upgrade.run(args.project_dir, args.source, repo=args.repo, write=args.write,
                           reviewed=args.reviewed, diff=args.diff)
    if args.command == "instructions":
        content = sys.stdin.buffer.read(16385) if args.binding_stdin else None
        changes = instructions.plan(args.project_dir, args.client or instructions.DEFAULT_TARGETS,
                                    binding_content=content)
        if args.write:
            instructions.apply(args.project_dir, changes)
        return {"applied_locally": args.write, "changes": [
            {**change.summary(), **({"diff": change.diff()} if args.diff else {})} for change in changes]}
    repo = args.repo or origin()
    if args.command == "connect":
        result = workflow.connect(repo, args.workspace, args.team, name=args.name, approved=args.approve,
                                  public_approved=args.approve_public, prepare=args.prepare,
                                  adopt_project=args.adopt_project,
                                  mapping=json.loads(args.mapping) if args.mapping else None)
        if isinstance(result, PreparedConnection):
            return {**asdict(result), "config_yaml": result.config.decode("utf-8")}
        return result
    if args.command == "audit-existing":
        return workflow.audit_existing(repo, args.workspace, args.team, args.project)
    if args.command in ("audit-context", "clean-context"):
        return context_audit.review(workflow, repo, args.document, write=args.command == "clean-context",
                                    reviewed=getattr(args, "reviewed", None))
    if args.command == "sync-cloud":
        return workflow.sync_cloud(repo, write=args.write)
    if args.command == "context":
        return workflow.context(repo, brief=args.brief)
    if args.command in ("states", "task", "document"):
        binding = workflow.bound(repo)[1].binding
        if args.command == "states":
            return workflow.linear.states(binding.team_id)
        if args.command == "document":
            return workflow.linear.document(binding.project_id, identifier(args.id))
        task = workflow.linear.task(binding.project_id, identifier(args.issue))
        require(task.team_id == binding.team_id, "Task belongs to another team")
        return {"task": task, "handoffs": workflow.linear.handoffs(task.id, latest=args.latest)}
    if args.command == "decision":
        return workflow.decision(repo, args.title, sys.stdin.read(), revision=args.revision)
    if args.command == "handoff":
        evidence = Handoff(**json.load(sys.stdin))
        return {"comment_id": workflow.work(repo, args.issue, args.revision, handoff=evidence)}
    mapping = json.loads(args.mapping) if args.mapping else None
    if args.command == "plan":
        return workflow.plan(repo, args.title, sys.stdin.read(), mapping=mapping, regression_of=args.regression_of)
    return workflow.work(repo, args.issue, args.revision, state=args.state, mapping=mapping,
                         accepted=args.accepted)


def main():
    args = parser().parse_args()
    try:
        workflow = None if args.command in ("instructions", "upgrade", "reconcile") else Workflow(
            GitHub(os.environ.get("GITHUB_TOKEN")), Linear(os.environ.get("LINEAR_API_KEY")))
        result = execute(args, workflow)
        print(json.dumps(result, default=asdict, indent=2))
        return 0
    except HPMError as error:
        failure = {"error": error.kind.value, "message": str(error)}
    except (ValueError, TypeError, KeyError, AttributeError, OSError):
        failure = {"error": "unavailable", "message": "Check input and provider responses. Rediscover before retrying"}
    print(json.dumps(failure), file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
