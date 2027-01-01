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

#: Narrowly scoped per-workflow/per-job write exceptions outside
#: ``ALLOWED_WRITE_SCOPES``. Each entry maps ``(workflow_filename, job_id)``
#: under ``.github/workflows/`` to the extra write scope(s) permitted for that
#: single job only.
SCOPED_WRITE_EXCEPTIONS: dict[tuple[str, str], frozenset[str]] = {
    ("auto-merge.yml", "auto-merge"): frozenset({"contents"}),
}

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


def _is_github_workflow(path: Path, filename: str) -> bool:
    """Return True when ``path`` is ``.github/workflows/<filename>``."""
    parts = path.parts
    return (
        len(parts) >= 3
        and parts[-1] == filename
        and parts[-2] == "workflows"
        and parts[-3] == ".github"
    )


def _permission_problems(
    workflow_name: str,
    permissions,
    scope: str,
    *,
    extra_write_scopes: frozenset[str] = frozenset(),
) -> list[str]:
    """Return the problems with one permission block."""
    problems: list[str] = []
    if permissions is None:
        return problems
    if not isinstance(permissions, dict):
        return [f"{workflow_name}: {scope} permissions must be a mapping"]
    allowed_write = ALLOWED_WRITE_SCOPES | extra_write_scopes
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
        elif value == "write" and name not in allowed_write:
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


#: ``${{ ... github.event... }}`` or ``${{ ... github.head_ref ... }}``
#: interpolated into a ``run:`` script.
#: Event payload fields (issue/PR titles, branch names, comment bodies)
#: are attacker-controlled; interpolating them into shell is the classic
#: Actions script-injection hole. They belong in ``env:`` instead.
_EVENT_INTERPOLATION_RE = re.compile(
    r"\$\{\{[^}]*\b(?:github\.event|github\.head_ref)\b", re.IGNORECASE
)

#: A checkout ``ref:`` naming the pull-request head.
_PR_HEAD_REF_RE = re.compile(
    r"github\.event\.pull_request\.head\b|github\.head_ref\b"
)


def _triggers(document) -> set[str]:
    """Return the set of trigger event names declared by ``on:``."""
    on = document.get("on") if isinstance(document, dict) else None
    if isinstance(on, str):
        return {on}
    if isinstance(on, list):
        return {item for item in on if isinstance(item, str)}
    if isinstance(on, dict):
        return {key for key in on if isinstance(key, str)}
    return set()


def _image_pin_problem(name: str, location: str, image) -> list[str]:
    """Return a problem when a container/service image is not pinned.

    A digest pin (``image@sha256:…``) or a non-``latest`` tag is
    acceptable; an untagged image floats to ``latest`` and ``:latest``
    itself is a moving target, so both are rejected.
    """
    if not isinstance(image, str) or not image.strip():
        return [f"{name}: {location} image must be a non-empty string"]
    image = image.strip()
    if "${{" in image:
        return [
            f"{name}: {location} image '{image}' is an expression and "
            "cannot be verified as pinned"
        ]
    if "@" in image:
        digest = image.rsplit("@", 1)[1]
        if re.fullmatch(r"sha256:[0-9a-fA-F]{64}", digest):
            return []
        return [
            f"{name}: {location} image '{image}' has a malformed digest pin"
        ]
    last = image.rsplit("/", 1)[-1]
    if ":" not in last:
        return [
            f"{name}: {location} image '{image}' has no tag or digest "
            "pin (it floats to ':latest')"
        ]
    tag = last.rsplit(":", 1)[1]
    if tag == "latest" or not tag:
        return [
            f"{name}: {location} image '{image}' uses the floating "
            "':latest' tag; pin a version tag or digest"
        ]
    return []


def _step_security_problems(
    name: str, location: str, step, *, pull_request_target: bool
) -> list[str]:
    """Return injection/pwn-request problems for one step."""
    problems: list[str] = []
    if not isinstance(step, dict):
        return problems
    run = step.get("run")
    if isinstance(run, str) and _EVENT_INTERPOLATION_RE.search(run):
        problems.append(
            f"{name}: {location} interpolates github.event.* directly "
            "into a run: script (script injection); pass it through "
            "an env: variable instead"
        )
    uses = step.get("uses")
    if (
        pull_request_target
        and isinstance(uses, str)
        and re.match(r"(?i)actions/checkout(@|$)", uses.strip())
    ):
        with_block = step.get("with")
        ref = with_block.get("ref") if isinstance(with_block, dict) else None
        if isinstance(ref, str) and _PR_HEAD_REF_RE.search(ref):
            problems.append(
                f"{name}: {location} checks out the pull-request head "
                f"('{ref}') under pull_request_target, executing "
                "untrusted code with a privileged token"
            )
    return problems


def _repo_root_for(path: Path) -> Path | None:
    """Return the repository root implied by a workflow/action path."""
    for parent in path.parents:
        if parent.name == ".github":
            return parent.parent
    return None


def _local_action_problems(
    path: Path, uses: str, location: str, root: Path | None
) -> list[str]:
    """Return problems for a local (``./…``) action/workflow reference.

    The reference must stay inside the repository and must exist: a
    ``./../`` escape reaches outside the reviewed tree, and a dangling
    local path fails only at workflow runtime, after merge.
    """
    if root is None:
        root = _repo_root_for(path)
    if root is None:
        return [
            f"{path.name}: {location} local action '{uses}' cannot be "
            "resolved (no .github directory above the workflow file)"
        ]
    target = (root / uses).resolve()
    try:
        target.relative_to(root.resolve())
    except ValueError:
        return [
            f"{path.name}: {location} local action '{uses}' escapes "
            "the repository"
        ]
    if target.suffix in (".yml", ".yaml"):
        if not target.is_file():
            return [
                f"{path.name}: {location} local workflow '{uses}' "
                "does not exist"
            ]
        return []
    if not target.is_dir() or not (
        (target / "action.yml").is_file() or (target / "action.yaml").is_file()
    ):
        return [
            f"{path.name}: {location} local action '{uses}' does not "
            "exist (no action.yml/action.yaml in that directory)"
        ]
    return []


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

    pull_request_target = "pull_request_target" in _triggers(document)

    for job_name, job in jobs.items():
        if not isinstance(job, dict):
            problems.append(f"{name}: job '{job_name}' is not a mapping")
            continue
        extra_write = (
            SCOPED_WRITE_EXCEPTIONS.get((path.name, job_name), frozenset())
            if _is_github_workflow(path, path.name)
            else frozenset()
        )
        problems.extend(
            _permission_problems(
                name,
                job.get("permissions"),
                f"job '{job_name}'",
                extra_write_scopes=extra_write,
            )
        )
        if job.get("secrets") == "inherit":
            problems.append(
                f"{name}: job '{job_name}' uses 'secrets: inherit', "
                "handing every repository secret to the called "
                "workflow; pass only the secrets it needs by name"
            )
        runs_on = job.get("runs-on")
        labels: list = []
        if isinstance(runs_on, str):
            labels = [runs_on]
        elif isinstance(runs_on, list):
            labels = runs_on
        elif isinstance(runs_on, dict):
            raw_labels = runs_on.get("labels")
            labels = raw_labels if isinstance(raw_labels, list) else [raw_labels]
        if any(
            isinstance(label, str) and label.strip().lower() == "self-hosted"
            for label in labels
        ):
            problems.append(
                f"{name}: job '{job_name}' runs on a self-hosted runner; "
                "this repository's workflows must use GitHub-hosted "
                "runners"
            )
        container = job.get("container")
        if container is not None:
            image = (
                container.get("image") if isinstance(container, dict) else container
            )
            problems.extend(
                _image_pin_problem(name, f"job '{job_name}' container", image)
            )
        services = job.get("services")
        if isinstance(services, dict):
            for service_name, service in services.items():
                image = (
                    service.get("image") if isinstance(service, dict) else service
                )
                problems.extend(
                    _image_pin_problem(
                        name, f"job '{job_name}' service '{service_name}'", image
                    )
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
                    problems.extend(
                        _step_security_problems(
                            name,
                            f"job '{job_name}' step {position + 1}",
                            step,
                            pull_request_target=pull_request_target,
                        )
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


def _pin_problems(
    path: Path, refs: list[tuple[str, str]], root: Path | None = None
) -> list[str]:
    """Return pinning problems for ``(uses, location)`` pairs in one file."""
    problems: list[str] = []
    for uses, location in refs:
        if uses.startswith(("./", "../", "/")):
            # Local references need no SHA pin, but they must stay
            # inside the repository and point at something real.
            problems.extend(_local_action_problems(path, uses, location, root))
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


def check_action_pins(path: Path, document=_NOT_LOADED, root: Path | None = None) -> list[str]:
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
    return _pin_problems(path, _iter_action_refs(document), root)


def check_composite_action_pins(path: Path, root: Path | None = None) -> list[str]:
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
        # A composite step's run: executes in the caller's context, so
        # github.event interpolation is script injection there too.
        # (docker:// steps are rejected by _pin_problems, as in
        # workflows: they cannot be pinned to a commit SHA.)
        problems.extend(
            _step_security_problems(
                path.name,
                f"step {position + 1}",
                step,
                pull_request_target=False,
            )
        )
    return problems + _pin_problems(path, refs, root)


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
        problems.extend(check_action_pins(path, document, root))

    actions_dir = root / ".github" / "actions"
    if actions_dir.is_dir():
        for path in sorted(actions_dir.rglob("action.yml")) + sorted(
            actions_dir.rglob("action.yaml")
        ):
            problems.extend(check_composite_action_pins(path, root))
    return problems
