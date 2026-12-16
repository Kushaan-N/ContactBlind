#!/bin/bash
#SBATCH --job-name=cb_env_libero
#SBATCH --account=pi_donghyunkim_umass_edu
#SBATCH --partition=cpu
#SBATCH --output=logs/%x-%j.out
#SBATCH --error=logs/%x-%j.err
#SBATCH --time=01:00:00
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
# Builds the LIBERO simulator environment (Sec. 4.1, Phase 1) and runs an import smoke test.
set -euo pipefail
source slurm/common.sh
module load uv/latest
module list
cd $CB_ROOT
LIBERO_COMMIT_FILE=envs/libero/LIBERO_COMMIT
mkdir -p $CB_SCRATCH/third_party
if [ ! -d $CB_SCRATCH/third_party/LIBERO/.git ]; then
  git clone https://github.com/Lifelong-Robot-Learning/LIBERO.git $CB_SCRATCH/third_party/LIBERO
fi
if [ -f $LIBERO_COMMIT_FILE ]; then
  git -C $CB_SCRATCH/third_party/LIBERO checkout -q "$(cat $LIBERO_COMMIT_FILE)"
else
  git -C $CB_SCRATCH/third_party/LIBERO rev-parse HEAD > $LIBERO_COMMIT_FILE
fi
echo "LIBERO commit: $(cat $LIBERO_COMMIT_FILE)"
uv venv --allow-existing --python 3.8 $CB_SCRATCH/venvs/libero
PY=$CB_SCRATCH/venvs/libero/bin/python
if [ ! -f envs/libero/requirements.lock ]; then
  uv pip compile envs/libero/requirements.in -o envs/libero/requirements.lock --python $PY \
    --extra-index-url https://download.pytorch.org/whl/cpu --index-strategy unsafe-best-match
fi
uv pip install --python $PY -r envs/libero/requirements.lock \
  --extra-index-url https://download.pytorch.org/whl/cpu --index-strategy unsafe-best-match
# LIBERO's top-level package directory has no __init__.py, so an editable install does not
# expose it. Put the checkout on the path with a .pth file instead.
echo "$CB_SCRATCH/third_party/LIBERO" > $CB_SCRATCH/venvs/libero/lib/python3.8/site-packages/libero_checkout.pth
source $CB_SCRATCH/venvs/libero/bin/activate
which python && python --version
# LIBERO asks for its config path interactively on first import. Pre-create it.
export LIBERO_CONFIG_PATH=$CB_SCRATCH/libero_config
mkdir -p $LIBERO_CONFIG_PATH
L=$CB_SCRATCH/third_party/LIBERO/libero/libero
cat > $LIBERO_CONFIG_PATH/config.yaml <<YAML
benchmark_root: $L
bddl_files: $L/bddl_files
init_states: $L/init_files
datasets: $CB_SCRATCH/datasets/libero
assets: $L/assets
YAML
python - <<'PY'
import mujoco, robosuite, numpy
print("mujoco", mujoco.__version__, "robosuite", robosuite.__version__, "numpy", numpy.__version__)
from libero.libero import benchmark
suite = benchmark.get_benchmark_dict()["libero_goal"]()
for i in range(suite.n_tasks):
    print(i, suite.get_task(i).language)
PY
