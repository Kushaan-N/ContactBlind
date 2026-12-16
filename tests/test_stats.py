"""Unit tests for the bootstrap, Holm correction and power simulation (spec Section 9)."""
import numpy as np
import pytest

from src.metrics.pairwise import pair_accuracy, score
from src.stats.bootstrap import (
    bootstrap_p_one_sided,
    hierarchical_bootstrap,
    percentile_interval,
    resample_unit,
)
from src.stats.corrections import holm
from src.stats.power import power_h1


def test_holm_known_example():
    out = holm({"a": 0.01, "b": 0.04, "c": 0.03, "d": 0.005, "e": 0.5})
    # Sorted: d .005*5=.025, a .01*4=.04, c .03*3=.09, b .04*2=.09 (monotone), e .5
    assert out["d"]["p_adj"] == pytest.approx(0.025)
    assert out["a"]["p_adj"] == pytest.approx(0.04)
    assert out["c"]["p_adj"] == pytest.approx(0.09)
    assert out["b"]["p_adj"] == pytest.approx(0.09)
    assert [out[k]["reject"] for k in "dacbe"] == [True, True, False, False, False]


def test_resample_unit_keeps_seed_matching():
    rng = np.random.default_rng(0)
    k = 8
    unit = {"succ": np.arange(k)[:, None] * np.ones((k, 3)), "fail": np.arange(k)[:, None] * np.ones((k, 3)), "gt": np.arange(k)}
    out = resample_unit(unit, [["succ", "fail", "gt"]], rng)
    assert np.array_equal(out["succ"][:, 0], out["gt"])
    assert np.array_equal(out["fail"][:, 0], out["gt"])


def _pair_units(rng, n, p_succ, p_fail, k=5, m=2):
    return [
        {"succ": (rng.random((k, m)) < p_succ).astype(float), "fail": (rng.random((k, m)) < p_fail).astype(float)}
        for _ in range(n)
    ]


def _acc(sample):
    diffs = [score(u["succ"]) - score(u["fail"]) for t in sample for u in sample[t]]
    return pair_accuracy(diffs, delta=0.05)


def test_bootstrap_interval_covers_and_separates():
    rng = np.random.default_rng(1)
    good = {"t1": _pair_units(rng, 40, 0.9, 0.1), "t2": _pair_units(rng, 40, 0.9, 0.1)}
    blind = {"t1": _pair_units(rng, 40, 0.8, 0.8), "t2": _pair_units(rng, 40, 0.8, 0.8)}
    reps_good = hierarchical_bootstrap(good, _acc, [["succ", "fail"]], n_boot=400, seed=0)
    reps_blind = hierarchical_bootstrap(blind, _acc, [["succ", "fail"]], n_boot=400, seed=0)
    lo_g, hi_g = percentile_interval(reps_good)
    lo_b, hi_b = percentile_interval(reps_blind)
    assert lo_g > 0.85
    assert lo_b < 0.5 < hi_b
    assert bootstrap_p_one_sided(reps_good - reps_blind, 0.0) < 0.01


def test_bootstrap_is_seeded():
    rng = np.random.default_rng(2)
    data = {"t": _pair_units(rng, 10, 0.7, 0.3)}
    a = hierarchical_bootstrap(data, _acc, [["succ", "fail"]], n_boot=50, seed=7)
    b = hierarchical_bootstrap(data, _acc, [["succ", "fail"]], n_boot=50, seed=7)
    assert np.array_equal(a, b)


def test_power_h1_monotone_and_size():
    null = power_h1(100, 0.7, 0.7, alpha=0.05, n_sim=300, n_boot=300, seed=0)
    big = power_h1(100, 0.9, 0.6, alpha=0.01, n_sim=300, n_boot=300, seed=0)
    assert null < 0.12
    assert big > 0.95
