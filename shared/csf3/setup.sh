#!/bin/bash
# Run on the CSF3 LOGIN node (it has internet; compute nodes do not), from ~/scratch/mic/repo.
#   bash shared/csf3/setup.sh                      first time: install uv, make folders
#   bash shared/csf3/setup.sh A.py B.py ...        after each code upload: cache the packages of the scripts you will run
# Docs: docs/notes/2026-12-15-csf3-for-the-team.md
set -euo pipefail
[ -f AGENTS.md ] && [ -d shared/csf3 ] || { echo "=== run from the repo copy: cd ~/scratch/mic/repo"; exit 2; }
S=$HOME/scratch/mic
mkdir -p "$S/uv-cache" logs data/_work
export PATH=$HOME/.local/bin:$PATH UV_CACHE_DIR=$S/uv-cache    # the cache lives on scratch: home is small
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
uv --version
for f in "$@"; do echo "=== caching packages for $f"; uv sync --script "$f"; done
echo "=== ready. Submit from here: sbatch -J NAME shared/csf3/gpu.sbatch uv run --script SCRIPT.py ARGS"
