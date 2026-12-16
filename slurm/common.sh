# Sourced by every job script. Paths and thread limits (cluster rules: bind to the allocation).
export CB_ROOT=/work/pi_donghyunkim_umass_edu/kushaan/ContactBlind
export CB_SCRATCH=/scratch4/workspace/knaskar_umass_edu-contactblind
export UV_CACHE_DIR=$CB_SCRATCH/uv_cache
export HF_HOME=$CB_SCRATCH/hf_cache
export OMP_NUM_THREADS="${SLURM_CPUS_PER_TASK:-1}"
export MKL_NUM_THREADS="${SLURM_CPUS_PER_TASK:-1}"
export OPENBLAS_NUM_THREADS="${SLURM_CPUS_PER_TASK:-1}"
echo "host=$(hostname) date=$(date -Is) job=${SLURM_JOB_ID:-none} commit=$(git -C $CB_ROOT rev-parse --short HEAD)"
export LIBERO_CONFIG_PATH=$CB_SCRATCH/libero_config
