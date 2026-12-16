"""Failure-mode labels as predicates on simulator state (spec Section 5.7).

Rules and thresholds are documented in notes/failure_label_rules.md. They were written
before any episode was labeled. Labels are computed from a per-step trace of one episode.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

import numpy as np

SUCCESS = "success"
MISS = "miss"
SLIP = "slip"
WEAK_PUSH = "weak_push"
KNOCK_OVER = "knock_over"
MISPLACE = "misplace"
ARM_FAILURE = "arm_failure"
OTHER = "other"
CONTACT_LABELS = (MISS, SLIP, WEAK_PUSH, KNOCK_OVER, MISPLACE)


@dataclass
class Thresholds:
    reach_dist_m: float = 0.05        # arm_failure: end effector never closer than this to the object
    lift_height_m: float = 0.03       # object counts as lifted above its initial height by this much
    tilt_deg: float = 45.0            # knock_over: object tilted from its initial orientation by more
    wrong_way_m: float = 0.03         # knock_over: displaced this far while moving away from the goal
    min_push_m: float = 0.005         # weak_push: object moved at least this much (it was really touched)
    close_cmd: float = 0.0            # gripper command above this is "close"
    grasp_window_steps: int = 15      # miss: steps after a close command in which finger contact must begin


@dataclass
class Trace:
    """Per-step record of one episode. T steps.

    eef_pos (T, 3); obj_pos (T, 3); obj_quat (T, 4) as w, x, y, z; gripper_cmd (T,);
    finger_contact (T,) bool: any gripper finger geom touching the target object;
    any_robot_contact (T,) bool: any robot geom touching the target object;
    success: this project's own task predicate at the end of the episode;
    goal_pos: goal position for push and place tasks (None for articulated tasks);
    in_goal_final: whether the object ends inside the goal region.
    """

    eef_pos: np.ndarray
    obj_pos: np.ndarray
    obj_quat: np.ndarray
    gripper_cmd: np.ndarray
    finger_contact: np.ndarray
    any_robot_contact: np.ndarray
    success: bool
    in_goal_final: bool
    goal_pos: Optional[np.ndarray] = None
    meta: dict = field(default_factory=dict)


def tilt_deg(q0, q) -> np.ndarray:
    """Angle in degrees between the object's initial up axis and its up axis over time."""
    def up(quat):
        w, x, y, z = np.moveaxis(np.asarray(quat, dtype=float), -1, 0)
        return np.stack([2 * (x * z + w * y), 2 * (y * z - w * x), 1 - 2 * (x * x + y * y)], axis=-1)

    u0 = up(q0)
    u = up(q)
    cos = np.clip(np.sum(u * u0, axis=-1), -1.0, 1.0)
    return np.degrees(np.arccos(cos))


def features(tr: Trace, th: Thresholds) -> dict:
    eef = np.asarray(tr.eef_pos, dtype=float)
    obj = np.asarray(tr.obj_pos, dtype=float)
    cmd_close = np.asarray(tr.gripper_cmd, dtype=float) > th.close_cmd
    fc = np.asarray(tr.finger_contact, dtype=bool)
    rc = np.asarray(tr.any_robot_contact, dtype=bool) | fc
    height = obj[:, 2] - obj[0, 2]
    lifted = height > th.lift_height_m
    T = len(obj)

    # Close events: steps where the command switches from open to close.
    close_starts = np.flatnonzero(cmd_close & ~np.r_[False, cmd_close[:-1]])
    closed_on_nothing = False
    for s in close_starts:
        if not fc[s : s + th.grasp_window_steps + 1].any():
            closed_on_nothing = True

    ever_lifted = bool(lifted.any())
    lost_while_closed = False
    released_by_command = False
    if ever_lifted:
        first_lift = int(np.flatnonzero(lifted)[0])
        after = np.arange(T) >= first_lift
        lost = after & ~fc & np.r_[False, fc[:-1]]  # contact present at t-1, gone at t
        for t in np.flatnonzero(lost):
            if cmd_close[t]:
                lost_while_closed = True
            else:
                released_by_command = True

    disp = obj - obj[0]
    planar = float(np.linalg.norm(disp[-1, :2]))
    wrong_way = 0.0
    if tr.goal_pos is not None:
        g = np.asarray(tr.goal_pos, dtype=float)[:2] - obj[0, :2]
        n = np.linalg.norm(g)
        if n > 1e-9:
            along = disp[:, :2] @ (g / n)
            wrong_way = float(max(0.0, -along.min()))
    return {
        "min_reach_dist": float(np.min(np.linalg.norm(eef - obj, axis=1))),
        "ever_robot_contact": bool(rc.any()),
        "ever_finger_contact": bool(fc.any()),
        "n_close_events": int(len(close_starts)),
        "closed_on_nothing": bool(closed_on_nothing),
        "ever_lifted": ever_lifted,
        "lost_while_closed": bool(lost_while_closed),
        "released_by_command": bool(released_by_command),
        "max_tilt_deg": float(np.max(tilt_deg(tr.obj_quat[0], tr.obj_quat))),
        "final_planar_disp": planar,
        "wrong_way_disp": wrong_way,
    }


def label(tr: Trace, th: Optional[Thresholds] = None) -> str:
    """Return one label. Rules are checked in a fixed order; the first that holds wins."""
    th = th or Thresholds()
    if tr.success:
        return SUCCESS
    f = features(tr, th)
    # 1. arm failure: never reached the object and never touched it.
    if f["min_reach_dist"] > th.reach_dist_m and not f["ever_robot_contact"]:
        return ARM_FAILURE
    # 2. slip: lifted, then contact lost while the gripper was still commanded closed.
    if f["ever_lifted"] and f["lost_while_closed"] and not tr.in_goal_final:
        return SLIP
    # 3. misplace: lifted, released by an open command, object ends outside the goal.
    if f["ever_lifted"] and f["released_by_command"] and not tr.in_goal_final:
        return MISPLACE
    # 4. knock over or collision: toppled, or pushed the wrong way.
    if f["max_tilt_deg"] > th.tilt_deg or f["wrong_way_disp"] > th.wrong_way_m:
        return KNOCK_OVER
    # 5. miss: the gripper closed and no finger touched the object within the window.
    if f["closed_on_nothing"] and not f["ever_lifted"]:
        return MISS
    # 6. weak push: touched and moved, never lifted, did not reach the goal.
    if f["ever_robot_contact"] and not f["ever_lifted"] and f["final_planar_disp"] >= th.min_push_m:
        return WEAK_PUSH
    return OTHER
