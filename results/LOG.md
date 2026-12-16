# Run log

One row per run (ground rule 7): date, command, commit hash, config path, config hash, outcome, wall time.
Cumulative GPU-hours per budget line are tracked in the second table (Section 7.1).

| Date | Command | Commit | Config | Config hash | Outcome | Wall time |
|---|---|---|---|---|---|---|
| 2026-12-16 | `sbatch slurm/env_analysis_and_tests.sbatch` (job 3276765) | 9aba46c | none | none | 20 unit tests passed (metrics, stats) | 24 s |
| 2026-12-16 | `sbatch slurm/env_libero.sbatch` (jobs 3276766 failed on import, 3277040 ok) | 9aba46c | envs/libero/requirements.lock | none | LIBERO env built: Python 3.8.20, MuJoCo 3.2.3, robosuite 1.4.1, LIBERO commit 8f1084e. 10 LIBERO-Goal tasks listed | 1 min |
| 2026-12-16 | `sbatch --constraint={cascadelake,zen3,icelake} slurm/determinism.sbatch` (jobs 3277302, 3277303, 3277304; earlier 3277176 to 3277178 failed on a script bug) | commit recorded in each file | args in file | in file | Within-node replay bit-identical in 12 of 12 cases on each of 3 CPU types. Files: results/phase1/determinism/327730[2-4]_*.json | 3 to 5 min each |
| 2026-12-16 | `sbatch slurm/determinism.sbatch --save-actions results/phase1/determinism/actions_fixed.npz` (3277494), then `--load-actions` on zen3 (3277495), icelake (3277496), cascadelake (3277497) | 4c69834 | args in file | in file | Fixed actions replayed across nodes. Intel Xeon Gold 5220 (two different nodes) and Intel Xeon Platinum 8352Y give identical state hashes in 12 of 12 cases. AMD EPYC 7543 differs in 12 of 12. Files: results/phase1/determinism/32774(94 to 97)_*.json | 2 to 6 min each |

## GPU-hours by budget line

| Budget line | Cap (GPU-h) | Used (GPU-h) |
|---|---|---|
| Ground-truth simulation and policy inference | 80 | 0 |
| Training E2-S and E2-M | 400 | 0 |
| E2-S generation | 650 | 0 |
| E2-M generation | 650 | 0 |
| E1 generation | 400 | 0 |
| Extra H5 configurations | 600 | 0 |
| Reserve | 220 | 0 |
