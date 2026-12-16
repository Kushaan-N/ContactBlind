"""Common evaluator interface (spec Section 13).

An evaluator is a generator (world model). Judges are separate objects
(src/judges). Adding an evaluator is one new file that subclasses Evaluator.
"""
from __future__ import annotations

import abc
from dataclasses import dataclass, field
from typing import Callable, Optional

import numpy as np


@dataclass
class RolloutRequest:
    """One generation request.

    init_frames: {view_name: uint8 array (T0, H, W, 3)} rendered from the simulator.
    actions: (T, A) array for Mode R (open-loop replay), or None for Mode C.
    policy: callable(obs_dict) -> action chunk (n, A) for Mode C, or None for Mode R.
    init_proprio: optional proprioceptive state at the initial frame, for policies
        that need it in Mode C (integrated forward from actions by the evaluator wrapper).
    """

    task: str
    init_frames: dict
    horizon: int
    n_samples: int
    seed: int
    actions: Optional[np.ndarray] = None
    policy: Optional[Callable] = None
    init_proprio: Optional[np.ndarray] = None
    meta: dict = field(default_factory=dict)

    @property
    def mode(self) -> str:
        if (self.actions is None) == (self.policy is None):
            raise ValueError("exactly one of actions (Mode R) or policy (Mode C) must be set")
        return "R" if self.actions is not None else "C"


@dataclass
class Rollout:
    """One generated sample. videos: {view_name: uint8 (T, H, W, 3)}."""

    videos: dict
    actions: np.ndarray
    sample_index: int
    seed: int


class Evaluator(abc.ABC):
    name: str = "base"

    @abc.abstractmethod
    def generate(self, request: RolloutRequest) -> list:
        """Return request.n_samples Rollout objects. Must be deterministic given request.seed."""
