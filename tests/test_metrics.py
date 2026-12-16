"""Unit tests on synthetic inputs with known answers (spec Section 8)."""
import numpy as np
import pytest

from src.metrics import decomposition as dc
from src.metrics import episode as ep
from src.metrics import pairwise as pw
from src.metrics import ranking as rk
from src.metrics import shortcut as sc
from src.metrics.stress import stress_score

K, M = 6, 4


def _verdicts(prob, rng):
    return (rng.random((K, M)) < prob).astype(float)


def _synthetic_pairs(evaluator, rng, n=60):
    """Build CD, OP and NN pair scores for an evaluator(gt_success, arm_similarity) -> P(verdict=1)."""
    cd_R, op, nn = [], [], []
    for _ in range(n):
        # CD: same arm (similarity 1 for both), outcomes 1 and 0.
        s1 = pw.score(_verdicts(evaluator(1, 1.0), rng))
        s0 = pw.score(_verdicts(evaluator(0, 1.0), rng))
        cd_R.append(float(pw.normalized_response(s1, s0, 1.0, 0.0)))
        # OP: both succeed, arm similarity 1 versus 0.2.
        a = pw.score(_verdicts(evaluator(1, 1.0), rng))
        b = pw.score(_verdicts(evaluator(1, 0.2), rng))
        op.append(abs(a - b))
        # NN: same condition, two independent full-size sample sets.
        c = pw.score(_verdicts(evaluator(1, 1.0), rng))
        d = pw.score(_verdicts(evaluator(1, 1.0), rng))
        nn.append(abs(c - d))
    return cd_R, op, nn


def test_perfect_evaluator_has_si_zero():
    rng = np.random.default_rng(0)
    out = sc.shortcut_summary(*_synthetic_pairs(lambda gt, sim: float(gt), rng))
    assert out["S_obj"] == pytest.approx(1.0)
    assert out["S_arm"] == 0.0
    assert out["SI"] == 0.0


def test_arm_similarity_evaluator_has_si_near_one():
    rng = np.random.default_rng(1)
    out = sc.shortcut_summary(*_synthetic_pairs(lambda gt, sim: sim, rng))
    assert abs(out["S_obj"]) < 0.1
    assert out["S_arm"] > 0.5
    assert out["SI"] > 0.9


def test_si_defined_when_both_zero():
    assert sc.shortcut_index(0.0, 0.0) == 0.5
    assert sc.shortcut_index(0.3, -0.2) == 1.0


def test_pair_accuracy_ties_and_hid():
    assert pw.pair_accuracy([0.5, 0.0, -0.5], delta=0.05) == pytest.approx(0.5)
    assert pw.pair_accuracy([0.04, -0.04], delta=0.05) == 0.5
    assert pw.pair_accuracy([0.2, 0.3], delta=0.05) == 1.0
    # HID pairs: an evaluator that cannot see the hidden parameter gives symmetric diffs.
    rng = np.random.default_rng(2)
    diffs = [pw.score(_verdicts(0.5, rng)) - pw.score(_verdicts(0.5, rng)) for _ in range(4000)]
    assert pw.pair_accuracy(diffs, delta=0.05) == pytest.approx(0.5, abs=0.03)


def test_normalized_response():
    assert float(pw.normalized_response(0.9, 0.1, 1.0, 0.0)) == pytest.approx(0.8)
    assert float(pw.normalized_response(0.5, 0.5, 1.0, 0.2)) == 0.0
    with pytest.raises(ValueError):
        pw.normalized_response(0.5, 0.5, 0.2, 0.2)


def test_ranking_perfect_and_reversed():
    p = np.array([0.1, 0.3, 0.5, 0.7, 0.9])
    assert rk.kendall_tau_b(p, p) == pytest.approx(1.0)
    assert rk.kendall_tau_b(-p, p) == pytest.approx(-1.0)
    assert rk.spearman(p ** 2, p) == pytest.approx(1.0)
    assert rk.pearson(2 * p + 1, p) == pytest.approx(1.0)
    assert np.isnan(rk.kendall_tau_b(np.ones(5), p))


def test_pooled_is_mean_of_within_task():
    p = np.array([0.1, 0.5, 0.9])
    s = {"a": p, "b": -p}
    assert rk.pooled(rk.kendall_tau_b, s, {"a": p, "b": p}) == pytest.approx(0.0)


def test_top_half():
    s = np.array([1.0, 2.0, 3.0, 4.0])
    p = np.array([0.1, 0.9, 0.5, 0.7])
    s_top, p_top = rk.top_half(s, p)
    assert sorted(p_top.tolist()) == [0.7, 0.9]
    assert sorted(s_top.tolist()) == [2.0, 4.0]


def test_contact_share():
    oi = [1, 1, 0, 0, 1]
    oj = [0, 0, 1, 0, 1]
    li = ["", "", "slip", "miss", ""]
    lj = ["miss", "arm_failure", "", "miss", ""]
    # Seeds 0, 1, 2 have exactly one failure: labels miss, arm_failure, slip.
    assert rk.contact_share(oi, li, oj, lj) == pytest.approx(2 / 3)
    assert np.isnan(rk.contact_share([1, 0], ["", "miss"], [1, 0], ["", "miss"]))


def test_policy_pair_table_discordance():
    s = [0.9, 0.2, 0.5]
    p = [0.8, 0.6, 0.61]
    rows = rk.policy_pair_table(s, p, lambda i, j: 0.5, min_gap=0.05)
    got = {(i, j): d for i, j, d, _, _ in rows}
    # Pair (1, 2) is a ground-truth tie (gap 0.01) and is excluded.
    assert got == {(0, 1): 0.0, (0, 2): 0.0}
    rows = rk.policy_pair_table([0.1, 0.2], [0.8, 0.2], lambda i, j: 1.0, min_gap=0.05)
    assert rows[0][2] == 1.0


def test_h3a_logistic_recovers_sign_and_size():
    rng = np.random.default_rng(3)
    n = 6000
    kappa = rng.random(n)
    gap = rng.random(n) * 0.8
    task = rng.integers(0, 4, n)
    logit = -1.0 + 2.0 * kappa - 3.0 * gap + 0.3 * (task == 2)
    d = (rng.random(n) < 1 / (1 + np.exp(-logit))).astype(float)
    assert rk.h3a_beta1(d, kappa, gap, task) == pytest.approx(2.0, abs=0.25)
    d0 = (rng.random(n) < 1 / (1 + np.exp(-(-1.0 - 3.0 * gap)))).astype(float)
    assert abs(rk.h3a_beta1(d0, kappa, gap, task)) < 0.25


def test_brier_and_ece():
    assert ep.brier([1, 0, 1], [1, 0, 1]) == 0.0
    assert ep.brier([0.5, 0.5], [1, 0]) == pytest.approx(0.25)
    assert ep.ece([1.0, 1.0, 0.0, 0.0], [1, 1, 0, 0]) == 0.0
    # Always says 1.0, true rate 0.5: calibration error 0.5.
    assert ep.ece([1.0] * 4, [1, 0, 1, 0]) == pytest.approx(0.5)


def test_failure_recall_and_success_hit_rate():
    outcome = [1, 1, 0, 0, 0, 0]
    labels = ["", "", "arm_failure", "arm_failure", "slip", "slip"]
    pred = [1, 0, 0, 0, 1, 1]  # catches arm failures, misses slips
    rec = ep.failure_recall_by_mode(pred, outcome, labels)
    assert rec["arm_failure"] == (1.0, 2)
    assert rec["slip"] == (0.0, 2)
    assert ep.success_hit_rate(pred, outcome) == 0.5
    # Calling everything a failure gives perfect recall and zero hit rate.
    assert ep.success_hit_rate([0] * 6, outcome) == 0.0


def test_decomposition():
    assert dc.classify_episode(False, False, False) == dc.CORRECT
    assert dc.classify_episode(False, True, True) == dc.GENERATOR
    assert dc.classify_episode(False, True, False) == dc.JUDGE
    assert dc.classify_episode(False, True, None) == dc.AMBIGUOUS
    out = dc.shares([dc.GENERATOR] * 6 + [dc.JUDGE] * 2 + [dc.AMBIGUOUS] * 2 + [dc.CORRECT] * 5)
    assert out["n_errors"] == 10
    assert out["h4_generator_share"] == pytest.approx(0.75)
    assert out["h4_ambiguous_to_generator"] == pytest.approx(0.8)
    assert out["h4_ambiguous_to_judge"] == pytest.approx(0.6)


def test_stress_score():
    assert stress_score(1.0, 0.0) == 1.0
    assert stress_score(0.5, 1.0) == 0.25
