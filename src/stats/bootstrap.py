"""Hierarchical bootstrap with task as a fixed stratum (spec Section 9).

Resampling order: units within task (pairs, matched pair couples, or policies),
then seeds within unit, then Monte Carlo samples within seed.

A unit is a dict of numpy arrays. Keys listed in `seed_groups` say which arrays
share a seed axis (axis 0) and are resampled with the same seed indices, so matched
members of a pair keep their seed matching. Arrays with a second axis have their
Monte Carlo samples resampled independently per array (samples are exchangeable
within a seed and independent across pair members).
"""
from __future__ import annotations

from typing import Callable, Sequence

import numpy as np


def resample_unit(unit: dict, seed_groups: Sequence[Sequence[str]], rng: np.random.Generator) -> dict:
    out = dict(unit)
    for group in seed_groups:
        k = len(unit[group[0]])
        idx = rng.integers(0, k, size=k)
        for key in group:
            arr = np.asarray(unit[key])
            if len(arr) != k:
                raise ValueError(f"arrays in seed group {group} must share axis 0")
            arr = arr[idx]
            if arr.ndim == 2:
                m = arr.shape[1]
                cols = rng.integers(0, m, size=(k, m))
                arr = np.take_along_axis(arr, cols, axis=1)
            out[key] = arr
    return out


def hierarchical_bootstrap(
    units_by_task: dict,
    stat_fn: Callable[[dict], float],
    seed_groups: Sequence[Sequence[str]],
    n_boot: int = 10_000,
    seed: int = 0,
    resample_units: bool = True,
) -> np.ndarray:
    """Return n_boot replicates of stat_fn(units_by_task_resampled).

    units_by_task: {task: [unit, ...]}. stat_fn receives the same structure.
    """
    rng = np.random.default_rng(seed)
    tasks = sorted(units_by_task)
    reps = np.empty(n_boot)
    for b in range(n_boot):
        sample = {}
        for t in tasks:
            units = units_by_task[t]
            n = len(units)
            idx = rng.integers(0, n, size=n) if resample_units else np.arange(n)
            sample[t] = [resample_unit(units[i], seed_groups, rng) for i in idx]
        reps[b] = stat_fn(sample)
    return reps


def percentile_interval(reps, level: float = 0.95):
    reps = np.asarray(reps, dtype=float)
    reps = reps[~np.isnan(reps)]
    a = (1 - level) / 2
    return float(np.quantile(reps, a)), float(np.quantile(reps, 1 - a))


def bootstrap_p_one_sided(reps, null_value: float) -> float:
    """One-sided bootstrap p-value for the alternative estimand > null_value.

    Fraction of replicates at or below the null, with the +1 correction so it is
    never exactly 0. Used only as the input to the Holm procedure; effect sizes and
    intervals are always reported next to it.
    """
    reps = np.asarray(reps, dtype=float)
    reps = reps[~np.isnan(reps)]
    return float((np.sum(reps <= null_value) + 1) / (len(reps) + 1))
