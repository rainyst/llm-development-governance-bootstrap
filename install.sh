#!/bin/sh
set -eu

SCRIPT_DIR=$(CDPATH= cd "$(dirname "$0")" && pwd)

if ! command -v uv >/dev/null 2>&1; then
    printf '%s\n' 'install.sh: uv is required; install uv and rerun.' >&2
    exit 127
fi

exec uv run --project "$SCRIPT_DIR/env" --locked python "$SCRIPT_DIR/bootstrap.py" "$@"
