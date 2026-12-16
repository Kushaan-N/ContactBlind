"""Per-episode quality metrics, Mode R only (spec Section 8.3)."""
from __future__ import annotations

import numpy as np


def brier(prob, outcome) -> float:
    prob = np.asarray(prob, dtype=float)
    outcome = np.asarray(outcome, dtype=float)
    return float(np.mean((prob - outcome) ** 2))


def ece(prob, outcome, n_bins: int = 10) -> float:
    """Expected calibration error with equal-width bins on [0, 1].

    With M Monte Carlo samples the probability takes only M + 1 values, so bins
    collapse onto those values. Report M next to any ECE number.
    """
    prob = np.asarray(prob, dtype=float)
    outcome = np.asarray(outcome, dtype=float)
    bins = np.minimum((prob * n_bins).astype(int), n_bins - 1)
    total = 0.0
    for b in range(n_bins):
        m = bins == b
        if m.any():
            total += m.mean() * abs(prob[m].mean() - outcome[m].mean())
    return float(total)


def failure_recall_by_mode(pred_success, outcome, labels) -> dict:
    """Of ground-truth failures with each label, the fraction the evaluator calls failures.

    pred_success: per-episode binary verdict (majority over samples, or a single sample).
    Returns {label: (recall, n)}.
    """
    pred_success = np.asarray(pred_success, dtype=bool)
    outcome = np.asarray(outcome, dtype=bool)
    labels = np.asarray(labels, dtype=object)
    out = {}
    for lab in sorted(set(labels[~outcome].tolist())):
        m = (~outcome) & (labels == lab)
        out[lab] = (float((~pred_success[m]).mean()), int(m.sum()))
    return out


def success_hit_rate(pred_success, outcome) -> float:
    """Fraction of true successes called successes.

    The spec (Section 8.3) calls this "precision on successes". By its stated
    definition it is the true positive rate on successes; the name here says what
    is computed. It stops an evaluator from looking good by calling everything a failure.
    """
    pred_success = np.asarray(pred_success, dtype=bool)
    outcome = np.asarray(outcome, dtype=bool)
    if not outcome.any():
        return float("nan")
    return float(pred_success[outcome].mean())
