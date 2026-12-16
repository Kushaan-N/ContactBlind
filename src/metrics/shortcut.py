"""Shortcut Index (spec Section 8.4).

S_obj: mean normalized response R over CD pairs (ideal 1).
S_arm: mean |score diff| over OP pairs minus the same over NN pairs, floored at 0 (ideal 0).
SI = S_arm / (S_arm + max(S_obj, 0)); defined as 0.5 if both terms are 0.

SI depends on the distribution of OP arm changes, which is why OP arm changes are
tied to the AD distance range (spec Section 5.4). Always report S_obj, S_arm and the
NN floor next to SI.
"""
from __future__ import annotations

import numpy as np


def s_obj(cd_R) -> float:
    return float(np.mean(np.asarray(cd_R, dtype=float)))


def s_arm(op_abs_diff, nn_abs_diff) -> float:
    op = float(np.mean(np.asarray(op_abs_diff, dtype=float)))
    nn = float(np.mean(np.asarray(nn_abs_diff, dtype=float)))
    return max(op - nn, 0.0)


def shortcut_index(s_arm_value: float, s_obj_value: float) -> float:
    num = max(s_arm_value, 0.0)
    den = num + max(s_obj_value, 0.0)
    if den == 0.0:
        return 0.5
    return num / den


def shortcut_summary(cd_R, op_abs_diff, nn_abs_diff) -> dict:
    so = s_obj(cd_R)
    sa = s_arm(op_abs_diff, nn_abs_diff)
    return {
        "S_obj": so,
        "S_arm": sa,
        "NN_floor": float(np.mean(np.asarray(nn_abs_diff, dtype=float))),
        "OP_raw": float(np.mean(np.asarray(op_abs_diff, dtype=float))),
        "SI": shortcut_index(sa, so),
    }
