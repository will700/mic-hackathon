#!/bin/bash
#SBATCH -p gpuA,gpuL          # A100 or L40S, whichever frees up first
#SBATCH -G 1                  # one card. CSF3 runs at most 4 cards per person at a time
#SBATCH -n 1
#SBATCH -c 8                  # cores to keep the card fed
#SBATCH --mem=64G             # host memory, not card memory. gpuA refuses more than 125G per card
#SBATCH -t 04:00:00           # shorter jobs start sooner; a timeout loses the whole run, so save per case
#SBATCH -o logs/%x_%j.out
# One GPU job on CSF3. Docs: docs/notes/2026-12-15-csf3-for-the-team.md
# Run from the repo copy on CSF3:  cd ~/scratch/mic/repo && sbatch -J NAME shared/csf3/gpu.sbatch uv run --script SCRIPT.py ARGS
# Never wrap the command in shared/overnight/launch: that needs the workstation's systemd.
exec bash shared/csf3/run.sh "$@"     # Slurm runs a copy of this file, so the path is from the repo root
