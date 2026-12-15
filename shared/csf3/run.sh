#!/bin/bash
# Called by gpu.sbatch and cpu.sbatch inside a CSF3 job. Runs the given command offline, with the cores it was given.
# Compute nodes have no internet, so every script's packages must be cached first on the login node: setup.sh SCRIPT.py
set -uo pipefail
[ -f AGENTS.md ] && [ -d shared/csf3 ] || { echo "=== run from the repo copy: cd ~/scratch/mic/repo"; exit 2; }
export PATH=$HOME/.local/bin:$PATH
export UV_CACHE_DIR=$HOME/scratch/mic/uv-cache UV_OFFLINE=1
n=${SLURM_CPUS_PER_TASK:-1}
export OMP_NUM_THREADS=$n MKL_NUM_THREADS=$n OPENBLAS_NUM_THREADS=$n NUMEXPR_NUM_THREADS=$n
export PYTHONUNBUFFERED=1                     # so the log fills as it goes, not at the end
echo "=== start $(date -Is) job ${SLURM_JOB_ID:-none} on $(hostname), $n cores"
command -v nvidia-smi >/dev/null && nvidia-smi -L
echo "=== command: $*"
"$@"; rc=$?
echo "=== exit $rc $(date -Is)"
exit $rc
