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
from .workflow import STATES, Workflow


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
    commands.add_parser("context")
    commands.add_parser("states")
    commands.add_parser("document").add_argument("id")
    read = commands.add_parser("task")
    read.add_argument("issue")
    for action in ("plan", "decision", "transition", "handoff"):
        command = commands.add_parser(action)
        command.add_argument("--write", action="store_true", required=True)
        if action in ("plan", "decision"):
            command.add_argument("title")
        else:
            command.add_argument("issue")
        if action != "plan":
            command.add_argument("--revision", required=action != "decision")
        if action in ("plan", "transition"):
            command.add_argument("--mapping", help="JSON object mapping six logical states to native IDs")
        if action == "transition":
            command.add_argument("state", choices=STATES)
            command.add_argument("--accepted", action="store_true")
    return cli


def origin():
    result = subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True, text=True)
    require(result.returncode == 0, "Specify --repo or a GitHub origin", Failure.UNAVAILABLE)
    return remote_name(result.stdout.strip())


def execute(args, workflow):
    repo = args.repo or origin()
    if args.command == "connect":
        return workflow.connect(repo, args.workspace, args.team, name=args.name, approved=args.approve,
                                public_approved=args.approve_public)
    if args.command == "context":
        return workflow.context(repo)
    if args.command in ("states", "task", "document"):
        binding = workflow.connect(repo).binding
        if args.command == "states":
            return workflow.linear.states(binding.team_id)
        if args.command == "document":
            documents = workflow.linear.documents(binding.project_id)
            doc = next((doc for doc in documents if doc.id == identifier(args.id)), None)
            require(doc, "Document unavailable in this project", Failure.NOT_FOUND)
            return doc
        task = workflow.linear.task(binding.project_id, identifier(args.issue))
        return {"task": task, "handoffs": workflow.linear.handoffs(task.id)}
    if args.command == "decision":
        return workflow.decision(repo, args.title, sys.stdin.read(), revision=args.revision)
    if args.command == "handoff":
        evidence = Handoff(**json.load(sys.stdin))
        return {"comment_id": workflow.work(repo, args.issue, args.revision, handoff=evidence)}
    mapping = json.loads(args.mapping) if args.mapping else None
    if args.command == "plan":
        return workflow.plan(repo, args.title, sys.stdin.read(), mapping=mapping)
    return workflow.work(repo, args.issue, args.revision, state=args.state, mapping=mapping,
                         accepted=args.accepted)


def main():
    args = parser().parse_args()
    try:
        workflow = Workflow(GitHub(os.environ.get("GITHUB_TOKEN")), Linear(os.environ.get("LINEAR_API_KEY")))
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
