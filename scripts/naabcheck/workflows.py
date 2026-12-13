# SPDX-License-Identifier: Apache-2.0
"""Validation of the GitHub Actions workflow files.

Licensed under the Apache License, Version 2.0.

Three properties are checked:

1. **Syntax and structure.** Every workflow parses as YAML (duplicate keys are
   rejected rather than silently last-wins), declares the required keys, and
   has a mapping of jobs.
2. **Permission hygiene.** The top-level permissions are exactly
   ``contents: read``. A job may add a narrowly scoped write permission, but only
   from a fixed allow-list, so that no workflow can grant broad write access by
   accident.
3. **Reusable-workflow caller shape.** A job that calls a reusable workflow
   (``jobs.<id>.uses``) may only use the keys GitHub supports for caller
   jobs; anything else (for example ``timeout-minutes`` or ``runs-on``)
   makes GitHub reject the whole workflow file at startup.

Action pinning is checked separately by :func:`check_action_pins`, which
:func:`check_workflows` combines with the structural checks. Pinning is
evaluated on the parsed YAML (job ``uses:`` and step ``uses:`` values), so
quoted values cannot hide a floating reference and commented-out lines
cannot raise a false alarm.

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

#: Keys GitHub supports on a reusable-workflow *caller* job
#: (``jobs.<job_id>.uses``). Any other key — ``timeout-minutes``, ``runs-on``,
#: ``steps``, … — invalidates the entire workflow file ("Unexpected value
#: 'timeout-minutes'"), so callers must bound the called workflow through
#: its own internal timeouts instead.
REUSABLE_CALLER_JOB_KEYS = frozenset(
    {
        "name",
        "uses",
        "with",
        "secrets",
        "strategy",
        "needs",
        "if",
        "concurrency",
        "permissions",
    }
)

#: A full commit SHA pin. Every remote action or reusable workflow must be
#: pinned this way — including same-organisation reusable workflows, whose
#: ``@main`` tracking would silently inherit upstream changes.
_COMMIT_SHA_RE = re.compile(r"^[0-9a-fA-F]{40}$")


def _build_loader():
    """Return a YAML loader that keeps ``on``/``off``/``yes``/``no`` as strings."""
    import yaml

    class _WorkflowLoader(yaml.SafeLoader):
        """A safe loader with YAML 1.2 boolean handling for trigger keys."""

        def construct_mapping(self, node, deep=False):  # noqa: D102
            # PyYAML silently keeps the last value for a duplicated key
            # (e.g. two `permissions:` blocks), which can hide the effective
            # configuration from reviewers. Treat duplicates as an error.
            seen: set[str] = set()
            for key_node, _value_node in node.value:
                if isinstance(key_node, yaml.ScalarNode):
                    key = key_node.value
                    if key in seen:
                        line = key_node.start_mark.line + 1
                        raise yaml.YAMLError(
                            f"duplicate key '{key}' at line {line}"
                        )
                    seen.add(key)
            return super().construct_mapping(node, deep=deep)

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


#: Sentinel distinguishing "no document supplied" from a parsed empty
#: document (``None``), for the optional-document parameters below.
_NOT_LOADED = object()


def check_workflow(path: Path, document=_NOT_LOADED) -> list[str]:
    """Return the problems found in one workflow file.

    ``document`` may carry an already-parsed YAML document so callers
    checking several properties of the same file parse it once.
    """
    import yaml

    if document is _NOT_LOADED:
        try:
            document = load_workflow(path)
        except yaml.YAMLError as error:
            return [f"{path.name}: invalid YAML: {error}"]
        except UnicodeDecodeError as error:
            return [f"{path.name}: not valid UTF-8: {error}"]
        except RecursionError:
            return [f"{path.name}: invalid YAML: document nested too deeply"]
        except OSError as error:
            return [f"{path.name}: unreadable file: {error.strerror or error}"]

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
        if "uses" in job and not isinstance(job.get("uses"), str):
            problems.append(
                f"{name}: job '{job_name}' uses must be a string, "
                f"found {type(job.get('uses')).__name__}"
            )
        if "uses" not in job and "steps" not in job:
            problems.append(
                f"{name}: job '{job_name}' declares neither 'steps' nor a "
                "reusable-workflow 'uses'; GitHub rejects such a job"
            )
        if "uses" not in job and "steps" in job:
            steps = job.get("steps")
            if not isinstance(steps, list):
                problems.append(
                    f"{name}: job '{job_name}' steps must be a list, "
                    f"found {type(steps).__name__}"
                )
            else:
                for position, step in enumerate(steps):
                    if not isinstance(step, dict):
                        problems.append(
                            f"{name}: job '{job_name}' step {position + 1} "
                            "must be a mapping"
                        )
                    elif not step:
                        problems.append(
                            f"{name}: job '{job_name}' step {position + 1} "
                            "is empty; a step must declare 'uses' or 'run'"
                        )
                    elif "uses" in step and not isinstance(step.get("uses"), str):
                        problems.append(
                            f"{name}: job '{job_name}' step {position + 1} "
                            f"uses must be a string, found "
                            f"{type(step.get('uses')).__name__}"
                        )
        if "uses" in job:
            for key in job:
                if key not in REUSABLE_CALLER_JOB_KEYS:
                    problems.append(
                        f"{name}: job '{job_name}' calls a reusable workflow "
                        f"but uses the unsupported caller key '{key}'; GitHub "
                        "supports only name/uses/with/secrets/strategy/needs/"
                        "if/concurrency/permissions on caller jobs and rejects "
                        "the whole workflow otherwise"
                    )

    return problems


def _iter_action_refs(document) -> list[tuple[str, str]]:
    """Return ``(uses_value, location)`` for every action reference.

    Covers reusable-workflow jobs (``jobs.<id>.uses``) and steps
    (``jobs.<id>.steps[].uses``) in the parsed document.
    """
    refs: list[tuple[str, str]] = []
    if not isinstance(document, dict):
        return refs
    jobs = document.get("jobs")
    if not isinstance(jobs, dict):
        return refs
    for job_name, job in jobs.items():
        if not isinstance(job, dict):
            continue
        job_uses = job.get("uses")
        if isinstance(job_uses, str) and job_uses.strip():
            refs.append((job_uses.strip(), f"job '{job_name}'"))
        steps = job.get("steps")
        if isinstance(steps, list):
            for position, step in enumerate(steps):
                if isinstance(step, dict):
                    step_uses = step.get("uses")
                    if isinstance(step_uses, str) and step_uses.strip():
                        refs.append(
                            (step_uses.strip(), f"job '{job_name}' step {position + 1}")
                        )
    return refs


def _pin_problems(path: Path, refs: list[tuple[str, str]]) -> list[str]:
    """Return pinning problems for ``(uses, location)`` pairs in one file."""
    problems: list[str] = []
    for uses, location in refs:
        if uses.startswith("./"):
            continue
        if uses.startswith("docker://"):
            problems.append(
                f"{path.name}: {location} uses Docker action '{uses}', "
                "which cannot be pinned to a commit SHA"
            )
            continue
        if "@" not in uses:
            problems.append(
                f"{path.name}: {location} action '{uses}' has no ref; "
                "pin it to a full commit SHA"
            )
            continue
        action, ref = uses.rsplit("@", 1)
        if _COMMIT_SHA_RE.match(ref):
            continue
        problems.append(
            f"{path.name}: {location} action '{action}' is pinned to "
            f"'{ref}' rather than a commit SHA"
        )
    return problems


def check_action_pins(path: Path, document=_NOT_LOADED) -> list[str]:
    """Return the problems with action pinning in one workflow file.

    Every remote action or reusable workflow must be pinned to a full
    commit SHA. Local actions (``./...``) live in this repository and need
    no pin. Docker actions (``docker://...``) cannot be SHA-pinned and are
    rejected outright. A file that does not parse yields no pin findings
    here; :func:`check_workflow` reports the syntax problem.
    """
    import yaml

    if document is _NOT_LOADED:
        try:
            document = load_workflow(path)
        except (yaml.YAMLError, OSError, UnicodeDecodeError, RecursionError):
            return []
    return _pin_problems(path, _iter_action_refs(document))


def check_composite_action_pins(path: Path) -> list[str]:
    """Return pinning problems in one composite action definition.

    A composite action's ``runs.steps[].uses`` executes with the caller's
    context, so its steps are held to the same full-SHA pinning policy as
    workflow steps; scanning only ``.github/workflows/`` would let a
    floating ``@v4`` hide inside ``.github/actions/*/action.yml``.
    """
    import yaml

    try:
        document = load_workflow(path)
    except (yaml.YAMLError, OSError, UnicodeDecodeError, RecursionError):
        return [f"{path.name}: invalid YAML or unreadable file"]
    problems: list[str] = []
    refs: list[tuple[str, str]] = []
    if not isinstance(document, dict):
        return [f"{path.name}: composite action definition is not a mapping"]
    runs = document.get("runs")
    if not isinstance(runs, dict):
        return [f"{path.name}: composite action has no 'runs' mapping"]
    steps = runs.get("steps")
    if runs.get("using") == "composite":
        if not isinstance(steps, list):
            problems.append(
                f"{path.name}: composite action 'runs.steps' must be a list"
            )
            steps = []
    elif steps is not None and not isinstance(steps, list):
        problems.append(f"{path.name}: 'runs.steps' must be a list")
        steps = []
    for position, step in enumerate(steps or []):
        if not isinstance(step, dict):
            problems.append(f"{path.name}: step {position + 1} must be a mapping")
        elif not step:
            problems.append(
                f"{path.name}: step {position + 1} is empty; "
                "a step must declare 'uses' or 'run'"
            )
        elif "uses" in step and not isinstance(step.get("uses"), str):
            problems.append(
                f"{path.name}: step {position + 1} uses must be a string, "
                f"found {type(step.get('uses')).__name__}"
            )
        else:
            step_uses = step.get("uses")
            if isinstance(step_uses, str) and step_uses.strip():
                refs.append((step_uses.strip(), f"step {position + 1}"))
    return problems + _pin_problems(path, refs)


def check_workflows(root: Path) -> list[str]:
    """Return every problem found across the workflow files."""
    problems: list[str] = []
    directory = root / ".github" / "workflows"
    if not directory.is_dir():
        problems.append(".github/workflows/ does not exist")
        paths = []
    else:
        paths = sorted(directory.glob("*.yml")) + sorted(directory.glob("*.yaml"))
        if not paths:
            problems.append(
                ".github/workflows/ contains no workflow files (*.yml or *.yaml)"
            )

    for path in paths:
        # Parse once per file: the structural check and the pin check
        # examine the same document.
        try:
            document = load_workflow(path)
        except Exception as error:  # noqa: BLE001 - reported as a finding below
            problems.append(
                f"{path.name}: cannot parse workflow file: {error}"
            )
            continue
        problems.extend(check_workflow(path, document))
        problems.extend(check_action_pins(path, document))

    actions_dir = root / ".github" / "actions"
    if actions_dir.is_dir():
        for path in sorted(actions_dir.rglob("action.yml")) + sorted(
            actions_dir.rglob("action.yaml")
        ):
            problems.extend(check_composite_action_pins(path))
    return problems
