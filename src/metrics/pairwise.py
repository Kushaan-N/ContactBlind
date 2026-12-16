"""Pairwise discrimination metrics (spec Section 8.2).

Conventions: a verdict array has shape (K, M): K seeds, M Monte Carlo samples,
entries in {0, 1} (or [0, 1]). The evaluator score s(c) is its mean.
"""
from __future__ import annotations

import numpy as np


def score(verdicts) -> float:
    """Evaluator score s(c): mean verdict over seeds and samples."""
    return float(np.asarray(verdicts, dtype=float).mean())


def pair_accuracy(diffs, delta: float) -> float:
    """Acc over pairs. diffs[i] = s(success member) - s(failure member).

    A pair counts 1 if diff > delta, 0.5 if |diff| <= delta (tie), 0 otherwise.
    """
    d = np.asarray(diffs, dtype=float)
    if d.size == 0:
        return float("nan")
    credit = np.where(d > delta, 1.0, np.where(d < -delta, 0.0, 0.5))
    return float(credit.mean())


def normalized_response(s_succ, s_fail, p_succ, p_fail):
    """R = (s_succ - s_fail) / (p_succ - p_fail). A perfect evaluator has R = 1."""
    gap = np.asarray(p_succ, dtype=float) - np.asarray(p_fail, dtype=float)
    if np.any(gap <= 0):
        raise ValueError("ground-truth gap must be positive for a CD or AD pair")
    return (np.asarray(s_succ, dtype=float) - np.asarray(s_fail, dtype=float)) / gap


def mean_abs_diff(s_a, s_b) -> float:
    """Mean absolute score difference over pairs (OP and NN pairs)."""
    d = np.abs(np.asarray(s_a, dtype=float) - np.asarray(s_b, dtype=float))
    return float(d.mean()) if d.size else float("nan")


def delta_1(acc_ad: float, acc_cd: float) -> float:
    """H1 estimand: Acc(AD) - Acc(CD), on one-to-one matched pairs."""
    return acc_ad - acc_cd
