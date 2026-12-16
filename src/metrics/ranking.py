"""Ranking agreement metrics (spec Section 8.1).

Pooled values are computed within task and then averaged. Tasks are never mixed
in one ranking.
"""
from __future__ import annotations

import numpy as np
from scipy import stats

CONTACT_LABELS = frozenset({"miss", "slip", "weak_push", "knock_over", "misplace"})
ARM_LABEL = "arm_failure"


def _safe(fn, s, p) -> float:
    s = np.asarray(s, dtype=float)
    p = np.asarray(p, dtype=float)
    if s.size < 2 or np.all(s == s[0]) or np.all(p == p[0]):
        return float("nan")
    return float(fn(s, p)[0])


def kendall_tau_b(s, p) -> float:
    return _safe(lambda a, b: stats.kendalltau(a, b, variant="b"), s, p)


def spearman(s, p) -> float:
    return _safe(stats.spearmanr, s, p)


def pearson(s, p) -> float:
    return _safe(stats.pearsonr, s, p)


def top_half(s, p):
    """Restrict to the top half of policies by ground truth (ties broken by order)."""
    s = np.asarray(s, dtype=float)
    p = np.asarray(p, dtype=float)
    n = (len(p) + 1) // 2
    idx = np.argsort(-p, kind="stable")[:n]
    return s[idx], p[idx]


def pooled(metric, s_by_task: dict, p_by_task: dict) -> float:
    """Mean over tasks of a within-task metric. NaN tasks are dropped."""
    vals = [metric(s_by_task[t], p_by_task[t]) for t in sorted(s_by_task)]
    vals = [v for v in vals if not np.isnan(v)]
    return float(np.mean(vals)) if vals else float("nan")


def delta_tau(s_a, p_a, s_c, p_c) -> float:
    """H3b estimand within one task: tau(arm pool) - tau(contact pool)."""
    return kendall_tau_b(s_a, p_a) - kendall_tau_b(s_c, p_c)


def contact_share(outcome_i, labels_i, outcome_j, labels_j) -> float:
    """kappa for a policy pair on matched seeds.

    Among seeds where exactly one of the two policies fails, the fraction where
    the failing episode carries a contact-type label. NaN if there are no such seeds.
    labels_* hold the failure label of each episode (ignored where it succeeded).
    """
    oi = np.asarray(outcome_i, dtype=bool)
    oj = np.asarray(outcome_j, dtype=bool)
    one_fails = oi != oj
    if not one_fails.any():
        return float("nan")
    fail_labels = np.where(oi, np.asarray(labels_j, dtype=object), np.asarray(labels_i, dtype=object))
    is_contact = np.array([lab in CONTACT_LABELS for lab in fail_labels])
    return float(is_contact[one_fails].mean())


def policy_pair_table(s, p, kappa_fn, min_gap: float):
    """Rows (i, j, D, kappa, abs_gap) for all policy pairs within one task.

    D = 1 if sign(s_i - s_j) != sign(p_i - p_j). Pairs with |p_i - p_j| < min_gap are
    excluded as ties. An evaluator tie (s_i == s_j) on a non-tied pair counts as
    discordant with weight one half, stored as D = 0.5.
    """
    s = np.asarray(s, dtype=float)
    p = np.asarray(p, dtype=float)
    rows = []
    for i in range(len(s)):
        for j in range(i + 1, len(s)):
            gap = p[i] - p[j]
            if abs(gap) < min_gap:
                continue
            ds = s[i] - s[j]
            d = 0.5 if ds == 0 else float(np.sign(ds) != np.sign(gap))
            rows.append((i, j, d, kappa_fn(i, j), abs(gap)))
    return rows


def fit_logistic(X, y, ridge: float = 1e-4, iters: int = 100):
    """Logistic regression by Newton steps with a small ridge on non-intercept terms.

    X has no intercept column (one is added). y may contain 0, 0.5, 1 (fractional
    responses are valid for the Bernoulli quasi-likelihood). Returns coefficients
    with the intercept first. The ridge keeps bootstrap replicates with separation finite.
    """
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    A = np.column_stack([np.ones(len(X)), X])
    pen = ridge * np.eye(A.shape[1])
    pen[0, 0] = 0.0
    beta = np.zeros(A.shape[1])
    for _ in range(iters):
        mu = 1.0 / (1.0 + np.exp(-np.clip(A @ beta, -30, 30)))
        w = np.clip(mu * (1 - mu), 1e-9, None)
        grad = A.T @ (y - mu) - pen @ beta
        hess = (A * w[:, None]).T @ A + pen
        step = np.linalg.solve(hess + 1e-10 * np.eye(len(beta)), grad)
        beta = beta + step
        if np.max(np.abs(step)) < 1e-8:
            break
    return beta


def h3a_beta1(D, kappa, abs_gap, task_ids) -> float:
    """H3a estimand: coefficient on kappa in logit(D) ~ kappa + abs_gap + task indicators."""
    D = np.asarray(D, dtype=float)
    kappa = np.asarray(kappa, dtype=float)
    abs_gap = np.asarray(abs_gap, dtype=float)
    task_ids = np.asarray(task_ids)
    keep = ~np.isnan(kappa)
    tasks = sorted(set(task_ids[keep].tolist()))
    dummies = [(task_ids[keep] == t).astype(float) for t in tasks[1:]]
    X = np.column_stack([kappa[keep], abs_gap[keep]] + dummies)
    return float(fit_logistic(X, D[keep])[1])
