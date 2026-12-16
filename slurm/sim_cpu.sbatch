#!/bin/bash
#SBATCH --job-name=cb_sim_cpu
#SBATCH --account=pi_donghyunkim_umass_edu
#SBATCH --partition=cpu
#SBATCH --constraint=intel
#SBATCH --output=logs/%x-%j.out
#SBATCH --error=logs/%x-%j.err
#SBATCH --time=01:00:00
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
# Generic CPU simulator job on Intel nodes (decision D29). Usage: sbatch slurm/sim_cpu.sbatch scripts/x.py [args]
set -euo pipefail
source slurm/common.sh
cd $CB_ROOT
source $CB_SCRATCH/venvs/libero/bin/activate
which python && python --version
PYTHONPATH=$CB_ROOT python "$@"
