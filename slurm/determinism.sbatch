#!/bin/bash
#SBATCH --job-name=cb_determinism
#SBATCH --account=pi_donghyunkim_umass_edu
#SBATCH --partition=cpu
#SBATCH --output=logs/%x-%j.out
#SBATCH --error=logs/%x-%j.err
#SBATCH --time=00:30:00
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
# Phase 1 determinism check (Sec. 4.1). CPU only, no rendering.
set -euo pipefail
source slurm/common.sh
module list
cd $CB_ROOT
source $CB_SCRATCH/venvs/libero/bin/activate
which python && python --version
PYTHONPATH=$CB_ROOT python scripts/check_determinism.py "$@"
