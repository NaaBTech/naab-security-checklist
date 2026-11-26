"""Validation of the GitHub Actions workflow files.

Licensed under the Apache License, Version 2.0.

Two properties are checked:

1. **Syntax and structure.** Every workflow parses as YAML, declares the required
   keys, and has a mapping of jobs.
2. **Permission hygiene.** The top-level permissions are exactly
   ``contents: read``. A job may add a narrowly scoped write permission, but only
   from a fixed allow-list, so that no workflow can grant broad write access by
   accident.

Note on YAML: PyYAML follows YAML 1.1, in which the bare key ``on`` is parsed
as the boolean ``True``. A loader that keeps ``on``, ``off``, ``yes`` and ``no``
as strings is used here so that a workflow's ``on:`` block can be inspected.
"""

from __future__ import annotations

import re
from pathlib import Path

#: Permissions a job may request in addition to the read-only baseline.
ALLOWED_JOB_PERMISSIONS = frozenset(
    {
        "contents",
        "security-events",
        "pages",
        "id-token",
        "actions",
        "pull-requests",
        "issues",
        "checks",
        "statuses",
    }
)

#: Permissions a job may never hold.
FORBIDDEN_JOB_PERMISSIONS = frozenset(
    {"write-all", "admin", "packages", "deployments", "repository-projects"}
)

#: The only permission value a job may use with a scope other than ``read``.
ALLOWED_WRITE_SCOPES = frozenset(
    {"security-events", "pages", "id-token", "actions", "pull-requests", "issues", "checks", "statuses"}
)

#: The expected top-level permission block for every workflow.
REQUIRED_TOP_LEVEL_PERMISSIONS = {"contents": "read"}

#: Required top-level keys in a workflow file.
REQUIRED_WORKFLOW_KEYS = ("name", "on", "jobs")

#: Pattern matching an action or reusable workflow reference in a ``uses:`` line.
ACTION_PIN_RE = re.compile(
    r"uses:\s*(?P<action>[\w.-]+/[\w.-]+(?:/[\w.-]+)*)@(?P<ref>\S+)"
)

#: Same-organization reusable workflows permitted to track ``@main``.
TRUSTED_ORG_WORKFLOW_PREFIX = "NaaBTech/.github/"

_COMMIT_SHA_RE = re.compile(r"^[0-9a-f]{40}$")


def _build_loader():
    """Return a YAML loader that keeps ``on``/``off``/``yes``/``no`` as strings."""
    import yaml

    class _WorkflowLoader(yaml.SafeLoader):
        """A safe loader with YAML 1.2 boolean handling for trigger keys."""

    _WorkflowLoader.yaml_implicit_resolvers = {
        key: [
            (tag, regexp)
            for tag, regexp in resolvers
            if tag != "tag:yaml.org,2002:bool"
        ]
        for key, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
    }
    _WorkflowLoader.add_implicit_resolver(
        "tag:yaml.org,2002:bool",
        re.compile(
            r"^(?:true|True|TRUE|false|False|FALSE)$"
        ),
        list("tTfF"),
    )

    def _ignore(loader, tag_suffix, node):  # noqa: ARG001
        """Tolerate the ``!!python/name:`` tag MkDocs uses for extensions."""
        return None

    _WorkflowLoader.add_multi_constructor(
        "tag:yaml.org,2002:python/name:", _ignore
    )

    return _WorkflowLoader


def load_workflow(path: Path):
    """Parse a workflow file, returning the document."""
    import yaml

    with path.open("r", encoding="utf-8") as handle:
        return yaml.load(handle, Loader=_build_loader())


def _permission_problems(workflow_name: str, permissions, scope: str) -> list[str]:
    """Return the problems with one permission block."""
    problems: list[str] = []
    if permissions is None:
        return problems
    if not isinstance(permissions, dict):
        return [f"{workflow_name}: {scope} permissions must be a mapping"]
    for name, value in permissions.items():
        if name in FORBIDDEN_JOB_PERMISSIONS:
            problems.append(
                f"{workflow_name}: {scope} requests the forbidden permission "
                f"'{name}'"
            )
        elif name not in ALLOWED_JOB_PERMISSIONS:
            problems.append(
                f"{workflow_name}: {scope} requests the unknown permission "
                f"'{name}'"
            )
        elif value == "write" and name not in ALLOWED_WRITE_SCOPES:
            problems.append(
                f"{workflow_name}: {scope} requests write access to "
                f"'{name}', which is not in the write allow-list"
            )
        elif value not in ("read", "write", "none"):
            problems.append(
                f"{workflow_name}: {scope} has an invalid value '{value}' for "
                f"'{name}'"
            )
    return problems


def check_workflow(path: Path) -> list[str]:
    """Return the problems found in one workflow file."""
    import yaml

    try:
        document = load_workflow(path)
    except yaml.YAMLError as error:
        return [f"{path.name}: invalid YAML: {error}"]

    if not isinstance(document, dict):
        return [f"{path.name}: the workflow is not a mapping"]

    name = document.get("name") or path.stem
    problems: list[str] = []

    for key in REQUIRED_WORKFLOW_KEYS:
        if key not in document:
            problems.append(f"{name}: missing the required key '{key}'")

    top_level = document.get("permissions")
    if top_level != REQUIRED_TOP_LEVEL_PERMISSIONS:
        problems.append(
            f"{name}: top-level permissions must be exactly "
            f"'contents: read', found {top_level!r}"
        )

    jobs = document.get("jobs")
    if not isinstance(jobs, dict) or not jobs:
        problems.append(f"{name}: 'jobs' must be a non-empty mapping")
        jobs = {}

    for job_name, job in jobs.items():
        if not isinstance(job, dict):
            problems.append(f"{name}: job '{job_name}' is not a mapping")
            continue
        problems.extend(
            _permission_problems(name, job.get("permissions"), f"job '{job_name}'")
        )

    return problems


def check_action_pins(path: Path) -> list[str]:
    """Return the problems with action pinning in one workflow file."""
    problems: list[str] = []
    for number, line in enumerate(
        path.read_text(encoding="utf-8").splitlines(), start=1
    ):
        match = ACTION_PIN_RE.search(line)
        if not match:
            continue
        action = match.group("action")
        ref = match.group("ref")
        if action.startswith(TRUSTED_ORG_WORKFLOW_PREFIX) and ref == "main":
            continue
        if _COMMIT_SHA_RE.match(ref):
            continue
        problems.append(
            f"{path.name}:{number}: action '{action}' is pinned to "
            f"'{ref}' rather than a commit SHA"
        )
    return problems


def check_workflows(root: Path) -> list[str]:
    """Return every problem found across the workflow files."""
    problems: list[str] = []
    directory = root / ".github" / "workflows"
    if not directory.is_dir():
        return [".github/workflows/ does not exist"]

    for path in sorted(directory.glob("*.yml")):
        problems.extend(check_workflow(path))
        problems.extend(check_action_pins(path))
    return problems
