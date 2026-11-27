# LLM Development Governance Bootstrap

A small, standalone installer for adding the LLM development governance bundle to a new project. The policy bundle is embedded; installation does not need credentials or access to another repository.

## Quick start

Requirements: `uv` and Python 3.11 or newer. On Linux, macOS, or WSL:

```sh
git clone https://github.com/rainyst/llm-development-governance-bootstrap.git
cd llm-development-governance-bootstrap
mkdir -p ../my-project
./install.sh ../my-project
```

The target directory must already exist. The installer refuses to overwrite managed files, rejects symlinked managed directories, preserves an existing `.gitignore`, and adds `/memory/` when needed.

## What gets installed

- Project-specific `AGENTS.md` and the core policy snapshot
- Feature, product-constitution, working-memory, and ADR templates
- Development-governance skill and a validator
- A governance-only GitHub Actions workflow

The installed workflow validates governance files; configure the target project's own tests and lint separately. The bundle records core policy revision 1 and its source commit. It does not include the source repository name.

## Local checks

```sh
sh -n install.sh
uv run --project env --locked python -m unittest discover -s tests -v
uv lock --project env --check
```

The `env/` directory contains the uv project and non-secret bundle provenance. No credentials are required or read by the installer.
