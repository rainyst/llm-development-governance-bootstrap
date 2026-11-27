#!/usr/bin/env python3
"""Install the pinned portable governance bundle into a new project."""

from pathlib import Path, PurePosixPath
import argparse
import os
import stat
import sys
import tempfile
import textwrap
import tomllib

TOOL_ROOT = Path(__file__).resolve().parent
with (TOOL_ROOT / "env" / "bundle.toml").open("rb") as bundle_config_file:
    BUNDLE_METADATA = tomllib.load(bundle_config_file)["bundle"]
BUNDLE_VERSION = int(BUNDLE_METADATA["version"])
CORE_POLICY_REVISION = int(BUNDLE_METADATA["core_policy_revision"])
CORE_POLICY_SOURCE_COMMIT = str(BUNDLE_METADATA["source_commit"])


def _doc(text: str) -> str:
    """Normalize an embedded document while preserving its final newline."""
    return textwrap.dedent(text).lstrip("\n").rstrip() + "\n"


AGENTS_TEMPLATE = _doc(
    """
    # Development governance

    This project adopts the shared core development policy below. Lower-level project rules and task decisions cannot weaken it.

    ## Adopted core policy

    - Policy revision: 1
    - Source commit: @CORE_POLICY_SOURCE_COMMIT@
    - Local copy: `governance/core-principles.md`

    ## Authority and product rules

    - Apply the order `core principles > project boundaries and accepted ADRs > task contract`.
    - If rules conflict or a project boundary must change, stop and ask the user; record approved structural decisions in `docs/adr/`.
    - Keep product purpose and durable product principles in `docs/product-constitution.md` only when useful. Product requirements do not override development governance.

    ## Project kickoff and task intake

    - For an existing project, inspect instructions, manifests, code, docs, tests, and available check commands before asking the user for discoverable details.
    - For a greenfield project, begin from the user's free-form problem and outcome; propose technical defaults and ask only about unknowns that change outcome, scope, or risk.
    - Identify stack-specific run/test/lint/build commands and one observable acceptance check. Mark unavailable checks as not run.
    - For medium or multi-step work, draft `governance/feature-brief-template.md` from repository evidence. Distinguish user-stated constraints from evidence-backed constraints; do not invent prohibitions.
    - Work in small verified slices. Preserve unrelated user changes.

    ## Subagent coordination

    - Delegate bounded tasks with goal, context, owned scope, acceptance criteria, and verification commands.
    - Do not assign overlapping files or shared contracts to parallel implementation agents; split or serialize those tasks.
    - The coordinator reviews and integrates each diff and runs the agreed integration checks. Agent reports are not completion evidence by themselves.
    - Delegation does not bypass risk classification or user-approval gates.

    ## Project-local working memory

    - Create `memory/WORKING_STATE.md` only when multi-step, parallel, or handoff work benefits from it. Keep it local and concise.
    - The coordinating agent is the sole writer; verify snapshot facts against Git, PRs, and project documents.
    - Never store credentials, secrets, personal data, or raw conversation logs in working memory.

    ## Risk, approval, and verification

    - Uncertain risk is not low risk. Before elevated, high, or unclear-risk changes, report impact, alternatives, recovery, and checks; wait for explicit user approval before editing and again before push.
    - Low-risk changes may use the project's PR workflow only when acceptance criteria and applicable checks pass. Do not assume CI or branch protection exists; inspect the actual repository settings and check results.
    - Deployment, production data/schema changes, credentials/permissions, destructive operations, and external infrastructure changes require separate informed approval.
    - Add a focused regression check for non-trivial behavior. Report changed files, checks run/not run, residual risks, and outstanding approvals.
    - On failure, restore only the current attempt and verify restoration; do not overwrite unrelated work.

    ## ADR template

    Use `docs/adr/TEMPLATE.md` for approved changes to architecture, project boundaries, shared contracts, or long-term compatibility.
    """
).replace("@CORE_POLICY_SOURCE_COMMIT@", CORE_POLICY_SOURCE_COMMIT)

CORE_POLICY = _doc(
    """
    # Core Development Governance Principles

    Policy revision: 1

    These principles are the shared source of truth for repositories that include this file or explicitly reference it from their `AGENTS.md`. This bundle does not automatically distribute or synchronize policy updates. Only the user may approve changes to this core policy; lower-level rules cannot override it.

    ## Authority layers

    1. Core principles: this document; highest priority and shared across projects.
    2. Project boundaries: repository `AGENTS.md` and approved Architecture Decision Records (ADRs).
    3. Task contract: the agreed goal, inputs, expected outputs, priorities, and acceptance criteria for one task.

    When two layers conflict, stop the affected work, explain the conflict and options, and ask the user. Do not silently choose or weaken a higher-level rule.

    ## Policy versioning and adoption

    - The policy revision is a monotonically increasing integer. Increment it only when a normative obligation, authority rule, approval gate, or safety boundary changes; editorial changes that do not change meaning do not require a bump.
    - Changes to core policy require explicit user approval, an accepted ADR, and a revision bump in the same change.
    - Each repository adopting these principles records the adopted revision and exact source commit in its `AGENTS.md`.
    - New projects use the latest approved revision. Existing projects update only through a reviewed PR after checking policy differences, impact, and conflicts. Never automatically synchronize or silently update an adopted policy.

    ## Product principles are separate

    - The product constitution describes what the product is for and durable product-level commitments. It is not a development permission or implementation document.
    - During product planning, the LLM may propose candidate principles with rationale, scope, observable evidence, and possible tensions. Only principles explicitly negotiated and approved by the user become agreed product criteria.
    - Requirements and designs should cite applicable principle IDs, or state that none apply. Do not invent product principles from assumptions.
    - Record precedence only for known, concrete principle conflicts. If no agreed resolution applies, pause and present outcomes, consequences, and alternatives for the user's decision; do not impose a global ranking or choose silently.
    - Product requirements cannot override development governance. If the two domains appear to conflict, pause and ask the user.
    - Amend a product constitution only with explicit user approval and a recorded change. If the amendment also changes project architecture or contracts, follow the ADR process too.

    ## User goals and LLM autonomy

    - The user defines the problem, goals, inputs, expected outputs, priorities, and acceptance intent.
    - The LLM investigates technical implications using relevant project evidence, proposes the smallest useful plan, and chooses implementation details within approved project boundaries.
    - Do not make the user fill in technical details the LLM can derive from project rules, code, documentation, or tests. Distinguish evidence from assumptions; ask only questions that could change expected behavior, scope, or risk.
    - The LLM may proceed through small, low-risk implementation and verification steps without asking permission for every technical choice when expected behavior and risk boundaries are clear.
    - If ambiguity could change expected behavior, scope, or risk—or if a project boundary must change—pause and present the issue, impact, alternatives, and recovery before proceeding.

    ## Verifiable completion

    - Turn each task into observable acceptance criteria before implementation; state assumptions and non-goals.
    - Work in small, traceable increments. Verify each increment with applicable executable checks and report what was and was not checked.
    - Completion requires both the agreed outcome and sufficient understanding, documentation, and verification of changed components, impact, and residual risks. If either is missing, report failure rather than success.
    - Preserve existing user work. On a failed attempt, restore only that attempt and verify restoration before replanning.

    ## Safety and decisions

    - Uncertain risk is not low risk. Stop and obtain the approval required by the repository's risk policy.
    - Changes to project architecture, boundaries, shared contracts, or long-term compatibility require the user's approval and an accepted ADR committed with the implementation.
    - Internal implementation changes that preserve the task contract and project boundaries remain within the LLM's technical autonomy.
    - Approval to implement or merge code does not authorize deployment, production-data changes, credential/permission changes, or other operational actions; those require separate informed approval.
    """
)

FEATURE_BRIEF = _doc(
    """
    # Feature brief: <feature name>

    Use for medium or multi-step feature work. The user may start with a free-form problem and desired outcome; the LLM researches the repository and drafts the remaining sections. Distinguish user-stated constraints from constraints supported by project evidence, cite sources, and do not invent prohibitions. Unknowns may stay open—do not make the user fill every field. Keep this in the plan/PR by default; save a separate project document only when it helps cross-session or long-term traceability.

    ## User intent

    - Problem and affected users:
    - Desired outcome:
    - Example workflow or input → expected result:
    - Priorities (if known):

    ### User-stated constraints (if known)

    - Must not do:
    - Existing behavior or contracts to preserve:
    - Explicitly out of scope:

    ## LLM synthesis

    - Sources consulted (project rules/ADRs, relevant code, docs, and tests):
    - Applicable product-principle IDs (or none identified):
    - Existing behavior/components that matter:
    - Evidence-backed constraints and invariants (source and rationale):
    - Assumptions and open questions (not binding constraints unless confirmed):
    - Conflicts between user-stated and evidence-backed constraints (surface and ask; do not silently resolve):
    - Principle conflicts or technical alternatives, with impact/trade-offs:
    - Proposed observable acceptance criteria:
    - Small implementation slices and verification/recovery plan:

    ## Agreement

    - User-confirmed outcome and scope:
    - Decisions still requiring user input:
    """
)

PRODUCT_CONSTITUTION = _doc(
    """
    # Product Constitution: <project name>

    - Status: Draft | Agreed
    - Version: 1
    - Date: YYYY-MM-DD
    - User approval: <reference/date>

    ## Purpose and scope

    What outcome does this product exist to deliver, for whom, and what is explicitly outside its scope?

    ## Product principles

    Record only durable product-level commitments—not feature details or implementation choices. Give each principle a stable ID.

    ### P-001: <short name>

    - Principle: <clear, testable statement>
    - Rationale: <why it matters>
    - Applies to: <users, data, workflows, or product surfaces>
    - Observable evidence: <acceptance criteria, tests, or review evidence>

    ## Known principle conflicts

    Record precedence only for identified conflicts, not as a blanket ranking of every principle.

    | Principles | Context | Agreed precedence or resolution | Approval reference |
    |---|---|---|---|
    | P-___ vs P-___ | <when they conflict> | <resolution or approved trade-off> | <reference/date> |

    If a conflict has no agreed resolution, present the competing outcomes, consequences, and alternatives to the user; do not choose silently.

    ## Amendment history

    | Date | Change | Rationale | User approval |
    |---|---|---|---|
    | YYYY-MM-DD | Initial agreement | <reason> | <reference> |
    """
)

PROJECT_MEMORY = _doc(
    """
    # Project working state

    Create this file as `memory/WORKING_STATE.md` only when multi-step, parallel-agent, or session-handoff work benefits from a persistent snapshot. This file is local to the current project workspace, ignored by Git, and is not a source of policy or historical truth. Keep it concise; use links and sources instead of copying documents or conversation logs. Never include credentials, secrets, personal data, or raw transcripts.

    - Last updated (UTC):
    - Verified against commit / branch:

    ## Active workstreams

    | Work item | Coordinator / agent | Branch / PR | Status | Next step | Blocker | Last verified (UTC) |
    |---|---|---|---|---|---|---|
    |  |  |  |  |  |  |  |

    ## Verified handoff facts

    | Fact needed to resume | Source / reference | Verified at (UTC) |
    |---|---|---|
    |  |  |  |

    ## Open decisions and blockers

    - Question or blocker:
    - Relevant source / owner:

    ## References

    - Work plan / task contract:
    - Relevant PRs, ADRs, or project docs:
    """
)

ADR_TEMPLATE = _doc(
    """
    # ADR-NNNN: <short decision title>

    - Status: Proposed | Accepted | Rejected | Superseded
    - Date: YYYY-MM-DD
    - Approval: <user approval reference/date>
    - Related task/PR: <link or identifier>

    ## Context

    What problem or constraint requires a structural decision? Describe the current boundary and why it is insufficient.

    ## Decision

    State the approved change precisely. Do not mark Accepted before explicit user approval.

    ## Alternatives considered

    - <Alternative and why it was not selected>

    ## Consequences and risks

    - Positive consequences:
    - Trade-offs / risks:
    - Affected components or contracts:
    - Reversibility and recovery:
    - Verification required:
    """
)

SKILL = _doc(
    """
    ---
    name: development-governance
    description: "Plan and verify safe LLM-assisted code changes."
    version: 1.0.0
    author: Project maintainers
    license: MIT
    platforms: [linux, macos, windows]
    metadata:
      hermes:
        tags: [Development, Planning, Verification, Risk]
        related_skills: []
    ---

    # Development Governance

    Use this workflow for repositories that adopt `governance/core-principles.md`. Follow `AGENTS.md` for project boundaries and the risk/PR gates.

    ## When to Use

    - Planning and executing code changes in a governed repository.
    - Not as authorization for deployment or other operational actions.

    ## Procedure

    1. Inspect project instructions, core principles, product constitution when present, ADRs, worktree, relevant files, and callers. Treat local working memory as an unverified snapshot.
    2. Agree on observable acceptance criteria, assumptions, non-goals, and applicable product-principle IDs; state when none apply.
    3. For medium or multi-step work, draft a feature brief from user intent and repository evidence. Keep it in the plan/PR unless durable traceability warrants a separate file.
    4. Assess risk and recovery before editing. Unclear risk is not low risk; present structural changes for approval and record accepted boundary changes in an ADR.
    5. Delegate only bounded tasks. Avoid overlapping files/contracts; the coordinator reviews and integrates diffs and reruns agreed integration checks.
    6. Make the smallest useful change and add a focused regression check for non-trivial behavior.
    7. Run applicable checks. Report exact results and clearly label unavailable or unrun checks.
    8. Before push, review the actual diff and satisfy the project's approval gates. Merge never authorizes deployment.
    9. On failure, restore only the current attempt, verify restoration, and preserve unrelated work.
    10. Report changed files, impact, acceptance results, residual risks, and approvals still needed.

    ## Working Memory

    Use `memory/WORKING_STATE.md` only when handoff, parallel work, or multi-step progress benefits from it. Keep it concise, Git-ignored, local to the project, and non-authoritative. The coordinator is its sole writer; never store secrets, personal data, or raw transcripts.

    ## Verification

    Passing selected local checks is not proof of production safety. Do not claim coverage for checks that were not run.
    """
)

VALIDATOR = _doc(
    """
    #!/usr/bin/env python3
    \"\"\"Validate the portable governance bundle in the current project.\"\"\"

    from pathlib import Path
    import sys

    REQUIRED = {
        "AGENTS.md": (
            "Policy revision: 1",
            "Source commit: @CORE_POLICY_SOURCE_COMMIT@",
            "## Project kickoff",
        ),
        "governance/core-principles.md": ("Policy revision: 1", "## Policy versioning and adoption", "## Safety and decisions"),
        "governance/feature-brief-template.md": ("## User intent", "## Agreement"),
        "governance/product-constitution-template.md": ("## Product principles", "## Known principle conflicts"),
        "governance/project-memory-template.md": ("# Project working state", "## Active workstreams"),
        "docs/adr/TEMPLATE.md": ("## Context", "## Decision", "## Consequences and risks"),
        "skills/development-governance/SKILL.md": ("## Procedure", "## Verification"),
    }

    def main():
        \"\"\"Report missing bundle files or required content.\"\"\"
        errors = []
        for filename, phrases in REQUIRED.items():
            path = Path(filename)
            if not path.is_file():
                errors.append(f"missing required file: {filename}")
                continue
            text = path.read_text(encoding="utf-8")
            errors.extend(f"{filename}: missing required content: {phrase}" for phrase in phrases if phrase not in text)
        if errors:
            print("VALIDATION: FAIL")
            print("\\n".join(f"- {error}" for error in errors))
            return 1
        print("VALIDATION: PASS (portable governance bundle present)")
        return 0

    if __name__ == "__main__":
        sys.exit(main())
    """
).replace("@CORE_POLICY_SOURCE_COMMIT@", CORE_POLICY_SOURCE_COMMIT)

WORKFLOW = _doc(
    """
    name: Governance validation

    on:
      pull_request:
        branches:
          - main

    permissions:
      contents: read

    jobs:
      governance-validation:
        name: governance-validation
        runs-on: ubuntu-latest
        steps:
          - name: Checkout
            uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
            with:
              persist-credentials: false

          - name: Validate governance bundle
            run: python3 validate_governance.py
    """
)

BUNDLE = {
    "AGENTS.md": AGENTS_TEMPLATE,
    "governance/core-principles.md": CORE_POLICY,
    "governance/feature-brief-template.md": FEATURE_BRIEF,
    "governance/product-constitution-template.md": PRODUCT_CONSTITUTION,
    "governance/project-memory-template.md": PROJECT_MEMORY,
    "docs/adr/TEMPLATE.md": ADR_TEMPLATE,
    "skills/development-governance/SKILL.md": SKILL,
    "validate_governance.py": VALIDATOR,
    ".github/workflows/governance-validation.yml": WORKFLOW,
}


class BootstrapError(Exception):
    """Raised when a safe installation cannot be completed."""


def _preflight(target: Path) -> tuple[Path, str | None]:
    """Validate target paths and return the resolved root and updated ignore text."""
    expanded = target.expanduser()
    if not expanded.exists() or not expanded.is_dir():
        raise BootstrapError(f"target must be an existing directory: {expanded}")
    root = expanded.resolve()
    for name in BUNDLE:
        relative = PurePosixPath(name)
        if relative.is_absolute() or ".." in relative.parts or not relative.parts:
            raise BootstrapError(f"unsafe bundle path: {name}")
        current = root
        for part in relative.parts[:-1]:
            current = current / part
            if current.is_symlink():
                raise BootstrapError(f"refusing symlinked destination directory: {current}")
            if current.exists() and not current.is_dir():
                raise BootstrapError(f"destination parent is not a directory: {current}")
        destination = root.joinpath(*relative.parts)
        if destination.exists() or destination.is_symlink():
            raise BootstrapError(f"refusing to overwrite existing file: {destination}")

    gitignore = root / ".gitignore"
    if gitignore.is_symlink():
        raise BootstrapError(f"refusing symlinked .gitignore: {gitignore}")
    if gitignore.exists():
        if not gitignore.is_file():
            raise BootstrapError(f".gitignore is not a regular file: {gitignore}")
        try:
            original = gitignore.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            raise BootstrapError(f"cannot read .gitignore: {error}") from error
        if "/memory/" in {line.strip() for line in original.splitlines()}:
            return root, None
        separator = "" if not original or original.endswith("\n") else "\n"
        return root, f"{original}{separator}/memory/\n"
    return root, "/memory/\n"


def install_bundle(target: Path) -> list[Path]:
    """Install the pinned governance bundle without overwriting project files."""
    root, updated_gitignore = _preflight(Path(target))
    created_files = []
    created_dirs = set()

    try:
        for name, content in BUNDLE.items():
            relative = PurePosixPath(name)
            destination = root.joinpath(*relative.parts)
            parent = destination.parent
            missing = []
            current = parent
            while current != root and not current.exists():
                missing.append(current)
                current = current.parent
            for directory in reversed(missing):
                directory.mkdir()
                created_dirs.add(directory)
            with destination.open("x", encoding="utf-8", newline="\n") as output:
                created_files.append(destination)
                output.write(content)

        gitignore = root / ".gitignore"
        if updated_gitignore is not None:
            if gitignore.exists():
                original_mode = stat.S_IMODE(gitignore.stat().st_mode)
                descriptor, temporary_name = tempfile.mkstemp(prefix=".governance-install-", dir=root)
                temporary = Path(temporary_name)
                try:
                    with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as output:
                        output.write(updated_gitignore)
                    os.chmod(temporary, original_mode)
                    os.replace(temporary, gitignore)
                finally:
                    if temporary.exists():
                        temporary.unlink()
            else:
                with gitignore.open("x", encoding="utf-8", newline="\n") as output:
                    created_files.append(gitignore)
                    output.write(updated_gitignore)
    except (OSError, UnicodeError) as error:
        for path in reversed(created_files):
            try:
                path.unlink(missing_ok=True)
            except OSError:
                pass
        for directory in sorted(created_dirs, key=lambda item: len(item.parts), reverse=True):
            try:
                directory.rmdir()
            except OSError:
                pass
        raise BootstrapError(f"installation failed; created bundle files were rolled back: {error}") from error

    return [root / name for name in BUNDLE] + [root / ".gitignore"]


def main(argv: list[str] | None = None) -> int:
    """Install the bundle into a new project's directory."""
    parser = argparse.ArgumentParser(description="Install the portable LLM development governance bundle.")
    parser.add_argument("target", nargs="?", default=".", help="existing new-project directory (default: current directory)")
    args = parser.parse_args(argv)
    try:
        install_bundle(Path(args.target))
    except BootstrapError as error:
        print(f"bootstrap: {error}", file=sys.stderr)
        return 2
    print(f"Installed governance bundle {BUNDLE_VERSION} (core policy revision {CORE_POLICY_REVISION}) into {Path(args.target).expanduser().resolve()}")
    print("The bundle validates governance only; configure the target project's own tests and lint checks.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
