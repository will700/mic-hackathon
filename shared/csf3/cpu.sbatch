#!/bin/bash
#SBATCH -p multicore          # processor partition, 2 or more cores
#SBATCH -n 1
#SBATCH -c 16                 # numpy, scikit-image and multiprocessing use these; a plain python loop does not
#SBATCH --mem=64G             # killed at the limit, with no warning
#SBATCH -t 04:00:00
#SBATCH -o logs/%x_%j.out
# One processor-only job on CSF3 (scoring sweeps, analysis). Docs: docs/notes/2026-12-15-csf3-for-the-team.md
# Run from the repo copy on CSF3:  cd ~/scratch/mic/repo && sbatch -J NAME shared/csf3/cpu.sbatch uv run --script SCRIPT.py ARGS
exec bash shared/csf3/run.sh "$@"
