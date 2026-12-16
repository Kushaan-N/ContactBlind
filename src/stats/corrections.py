"""Multiplicity corrections (spec Section 9)."""
from __future__ import annotations

import numpy as np


def holm(pvals: dict, alpha: float = 0.05) -> dict:
    """Holm step-down. Returns {name: {"p", "p_adj", "reject"}}."""
    names = sorted(pvals, key=lambda k: pvals[k])
    m = len(names)
    out = {}
    running = 0.0
    for rank, name in enumerate(names):
        adj = min(1.0, (m - rank) * pvals[name])
        running = max(running, adj)
        out[name] = {"p": pvals[name], "p_adj": running, "reject": bool(running <= alpha)}
    return out
