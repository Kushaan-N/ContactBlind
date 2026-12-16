"""Judge versus generator decomposition, H4 (spec Section 8.5).

Defined for the J-VLM verdict only. J-track supplies the object outcome shown in the
generated video, so with J-track as the judge there is no judge error by construction.
"""
from __future__ import annotations

import numpy as np

GENERATOR, JUDGE, AMBIGUOUS, CORRECT = "generator", "judge", "ambiguous", "correct"


def classify_episode(gt_success: bool, verdict_success: bool, shown_outcome) -> str:
    """Classify one CD-pair episode.

    shown_outcome: True or False for the object outcome visible in the generated
    video, or None if the video is too degraded to tell (object vanished,
    duplicated or morphed).
    """
    if bool(verdict_success) == bool(gt_success):
        return CORRECT
    if shown_outcome is None:
        return AMBIGUOUS
    if bool(shown_outcome) != bool(gt_success):
        return GENERATOR
    return JUDGE


def shares(classes) -> dict:
    """Shares among erroneous episodes, the H4 estimand, and its sensitivity bounds."""
    c = np.asarray([x for x in classes if x != CORRECT], dtype=object)
    n = len(c)
    g = int((c == GENERATOR).sum())
    j = int((c == JUDGE).sum())
    a = int((c == AMBIGUOUS).sum())
    nan = float("nan")
    return {
        "n_errors": n,
        "generator_share_all": g / n if n else nan,
        "judge_share_all": j / n if n else nan,
        "ambiguous_share_all": a / n if n else nan,
        "h4_generator_share": g / (g + j) if (g + j) else nan,
        "h4_ambiguous_to_generator": (g + a) / n if n else nan,
        "h4_ambiguous_to_judge": g / n if n else nan,
    }
