# Commit hash map

On 2026-12-16 the first eight working commits were rebuilt as one commit per file before
the first push (Kushaan's request: one commit per file, no co-author trailer). File
contents did not change. Result files under `results/` and rows in `results/LOG.md`
written before the rebuild record the old hashes. Each old hash maps to the new commit
whose tree is identical to it (checked with `git rev-parse <hash>^{tree}`).

| Old hash (in result files and LOG.md) | New hash (same tree) | Original commit subject |
|---|---|---|
| 9aba46c | a1cb836 | Phase 0: repo layout (Sec. 13), novelty and availability notes (Sec. 10), metrics and stats with unit tests (Sec. 8, 9) |
| f3285cd | 4515156 | Phase 1: LIBERO env build (pinned MuJoCo 3.2.3), sim wrapper, determinism check, failure-label rules with tests (Sec. 4.1, 5.7) |
| d537a4e | 94fe814 | Determinism check: handle region-type objects of interest (Sec. 4.1) |
| 4c69834 | 71c7d55 | Determinism check: replay a fixed action file across node types (Sec. 4.1) |
| e5a0077 | e1b6c79 | Phase 1: determinism results across node types, pin ground truth to Intel nodes (Sec. 4.1) |
| bde790e | aa5ad71 | Phase 1: oracle framework with phases and trace recorder, exploratory grasp sweep (Sec. 5.1) |
| ef9ab95 | ba5efd5 | Oracle: settle phase, fix placement offset sign (Sec. 5.1) |
| 955ff34 | f0ec5fc | Phase 1: log oracle development runs for task 8 (Sec. 5.1) |
