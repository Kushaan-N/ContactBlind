"""Scripted oracles with explicit phases (spec Section 5.1).

An oracle is a list of phases. Each phase drives the end effector toward a target with a
proportional controller in the OSC delta action space and holds one gripper command.
Running an oracle in the simulator yields a fixed action sequence plus a per-step trace.
Pairs are then built by editing that sequence and replaying it open loop (Mode R).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, List, Optional

import numpy as np

from src.envs.failure_labels import Trace

GRIP_OPEN, GRIP_CLOSE = -1.0, 1.0
SETTLE_STEPS = 10


@dataclass
class Phase:
    name: str
    target: Optional[Callable]  # f(sim, ctx) -> world xyz, or None to hold position
    grip: float
    max_steps: int
    tol_m: float = 0.004
    min_steps: int = 0
    max_action: float = 0.6


def p_action(eef, target, grip, max_action, gain=0.5, pos_unit=0.05):
    a = np.zeros(7)
    a[:3] = np.clip(gain * (np.asarray(target) - np.asarray(eef)) / pos_unit, -max_action, max_action)
    a[6] = grip
    return a


class Recorder:
    """Collects the per-step quantities that the failure-label rules need."""

    def __init__(self, sim, obj_name):
        self.sim, self.obj = sim, obj_name
        self.rows = {k: [] for k in ("eef", "pos", "quat", "grip", "fc", "rc", "phase")}

    def _touch(self):
        fc = rc = False
        for c in self.sim.contacts():
            b1, b2 = c["body1"] or "", c["body2"] or ""
            for robot, other in ((b1, b2), (b2, b1)):
                if other.startswith(self.obj) and ("gripper0" in robot or "robot0" in robot):
                    rc = True
                    if "finger" in robot:
                        fc = True
        return fc, rc

    def add(self, grip, phase):
        pos, quat = self.sim.object_pose(self.obj)
        fc, rc = self._touch()
        r = self.rows
        r["eef"].append(self.sim.eef_pos()); r["pos"].append(pos); r["quat"].append(quat)
        r["grip"].append(grip); r["fc"].append(fc); r["rc"].append(rc); r["phase"].append(phase)

    def trace(self, success, in_goal_final, goal_pos=None) -> Trace:
        r = self.rows
        return Trace(
            eef_pos=np.array(r["eef"]), obj_pos=np.array(r["pos"]), obj_quat=np.array(r["quat"]),
            gripper_cmd=np.array(r["grip"]), finger_contact=np.array(r["fc"]),
            any_robot_contact=np.array(r["rc"]), success=bool(success),
            in_goal_final=bool(in_goal_final), goal_pos=goal_pos, meta={"phase": list(r["phase"])},
        )


def run_oracle(sim, flat_state, phases: List[Phase], obj_name: str, ctx: Optional[dict] = None):
    """Closed-loop run of the phases. Returns (actions (T, 7), Recorder, phase_bounds)."""
    ctx = dict(ctx or {})
    sim.reset_to(flat_state)
    rec = Recorder(sim, obj_name)
    actions, bounds = [], {}
    for ph in phases:
        start = len(actions)
        hold = sim.eef_pos().copy()
        tgt = ph.target(sim, ctx) if ph.target is not None else hold  # target fixed at phase start
        for i in range(ph.max_steps):
            eef = sim.eef_pos()
            if i >= ph.min_steps and np.linalg.norm(tgt - eef) < ph.tol_m:
                break
            a = p_action(eef, tgt, ph.grip, ph.max_action)
            sim.step(a)
            actions.append(a)
            rec.add(ph.grip, ph.name)
        bounds[ph.name] = (start, len(actions))
    return np.array(actions), rec, bounds


def replay(sim, flat_state, actions, obj_name: str):
    """Open-loop replay with recording (Mode R ground truth)."""
    sim.reset_to(flat_state)
    rec = Recorder(sim, obj_name)
    for a in actions:
        sim.step(a)
        rec.add(float(a[6]), "replay")
    return rec


def pick_place_phases(obj: str, goal: str, grasp_offset, place_offset, hover=0.12, close_steps=20, open_steps=15):
    """Pick `obj` at obj_pos + grasp_offset, carry, release at goal_pos + place_offset."""
    go = np.asarray(grasp_offset, dtype=float)
    po = np.asarray(place_offset, dtype=float)
    up = np.array([0.0, 0.0, hover])

    def obj_pos(sim, ctx):
        return sim.object_pose(obj)[0]

    def goal_pos(sim, ctx):
        return sim.object_pose(goal)[0]

    # The end effector holds the object at offset `go` from the object's center, so placing
    # the object at the goal means sending the end effector to goal + go (planar part).
    # LIBERO init states are not settled (objects drop a few cm), hence the settle phase.
    return [
        Phase("settle", None, GRIP_OPEN, SETTLE_STEPS, min_steps=SETTLE_STEPS),
        Phase("approach", lambda s, c: obj_pos(s, c) + go + up, GRIP_OPEN, 120),
        Phase("descend", lambda s, c: obj_pos(s, c) + go, GRIP_OPEN, 80),
        Phase("grasp", None, GRIP_CLOSE, close_steps, min_steps=close_steps),
        Phase("lift", lambda s, c: s.eef_pos() + up, GRIP_CLOSE, 80),
        Phase("transport", lambda s, c: goal_pos(s, c) + po + go * [1, 1, 0] + up, GRIP_CLOSE, 150),
        Phase("lower", lambda s, c: goal_pos(s, c) + po + go * [1, 1, 0], GRIP_CLOSE, 80),
        Phase("release", None, GRIP_OPEN, open_steps, min_steps=open_steps),
        Phase("retreat", lambda s, c: s.eef_pos() + up, GRIP_OPEN, 60),
    ]
