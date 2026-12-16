"""Power by simulation (spec Section 9). Inputs come from pilot estimates only."""
from __future__ import annotations

import numpy as np

from src.metrics.pairwise import pair_accuracy
from src.metrics.ranking import kendall_tau_b


def power_h1(
    n_pairs: int,
    acc_ad: float,
    acc_cd: float,
    alpha: float,
    n_sim: int = 2000,
    n_boot: int = 1000,
    seed: int = 0,
) -> float:
    """Power of the matched-pair bootstrap test of Acc(AD) - Acc(CD) > 0.

    Simplified model: each pair's credit is Bernoulli with the given accuracy,
    independent between the CD and AD member of a matched couple. alpha is the
    per-test level after the Holm adjustment for the smallest p-value (alpha / m),
    which is conservative.
    """
    rng = np.random.default_rng(seed)
    hits = 0
    for _ in range(n_sim):
        ad = rng.random(n_pairs) < acc_ad
        cd = rng.random(n_pairs) < acc_cd
        d = ad.astype(float) - cd.astype(float)
        idx = rng.integers(0, n_pairs, size=(n_boot, n_pairs))
        reps = d[idx].mean(axis=1)
        p = (np.sum(reps <= 0) + 1) / (n_boot + 1)
        hits += p <= alpha
    return hits / n_sim


def simulate_tau(p_true, score_fn, k_eval: int, n_sim: int, rng) -> np.ndarray:
    """Distribution of Kendall tau between noisy evaluator scores and ground truth.

    score_fn maps the ground-truth rate vector to the evaluator's expected score
    per policy; scores are then binomial means over k_eval verdicts.
    """
    p_true = np.asarray(p_true, dtype=float)
    mu = np.clip(score_fn(p_true), 0, 1)
    taus = np.empty(n_sim)
    for i in range(n_sim):
        s = rng.binomial(k_eval, mu) / k_eval
        taus[i] = kendall_tau_b(s, p_true)
    return taus


__all__ = ["power_h1", "simulate_tau", "pair_accuracy"]
