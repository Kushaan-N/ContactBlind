#!/bin/bash
#SBATCH --job-name=cb_env_analysis_tests
#SBATCH --account=pi_donghyunkim_umass_edu
#SBATCH --partition=cpu
#SBATCH --output=logs/%x-%j.out
#SBATCH --error=logs/%x-%j.err
#SBATCH --time=00:45:00
#SBATCH --cpus-per-task=4
#SBATCH --mem=8G
# Builds the analysis environment from its lockfile and runs the unit tests (Sec. 8, 9, 13).
set -euo pipefail
source slurm/common.sh
module load uv/latest
module list
cd $CB_ROOT
uv venv --allow-existing --python 3.11 $CB_SCRATCH/venvs/analysis
uv pip install --python $CB_SCRATCH/venvs/analysis/bin/python -r envs/analysis/requirements.lock
source $CB_SCRATCH/venvs/analysis/bin/activate
which python && python --version
python -m pytest -q
