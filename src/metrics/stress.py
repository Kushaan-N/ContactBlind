"""Stress-test score for H5 (spec Section 8.6). Frozen form: mean of Acc(CD) and (1 - SI)."""
from __future__ import annotations


def stress_score(acc_cd: float, si: float) -> float:
    return 0.5 * (acc_cd + (1.0 - si))
