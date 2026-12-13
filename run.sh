#!/usr/bin/env bash
# Installs uv if needed; uv then fetches Python and the libraries automatically.
set -e
cd "$(dirname "$0")"
export PATH="$HOME/.local/bin:$PATH"
command -v uv >/dev/null 2>&1 || curl -LsSf https://astral.sh/uv/install.sh | sh
exec uv run --no-project --python 3.12 --with-requirements requirements.txt launch.py "$@"
