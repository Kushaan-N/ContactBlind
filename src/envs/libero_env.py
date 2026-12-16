"""LIBERO simulator wrapper: state reset, pose and contact extraction (spec Section 4.1).

Runs under the `libero` environment (Python 3.8, MuJoCo pinned below 3.4).
Ground truth is always produced by restoring a saved flattened MuJoCo state, never by
relying on the benchmark's reset randomization.
"""
from __future__ import annotations

import hashlib
import os
from typing import Dict, List, Optional

import numpy as np

SUITE = "libero_goal"
NOOP = np.array([0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -1.0])
# OSC_POSE delta controller (robosuite 1.4.x osc_pose.json): one action unit per step.
POS_UNIT_M = 0.05
ROT_UNIT_RAD = 0.5
CONTROL_HZ = 20


def _suite():
    from libero.libero import benchmark

    return benchmark.get_benchmark_dict()[SUITE]()


def task_language(task_id: int) -> str:
    return _suite().get_task(task_id).language


def init_states(task_id: int) -> np.ndarray:
    return np.asarray(_suite().get_task_init_states(task_id))


class LiberoSim:
    """One LIBERO-Goal task. `render=False` needs no GL context (CPU nodes)."""

    def __init__(self, task_id: int, render: bool = False, cam_hw: int = 256, env_seed: int = 0):
        from libero.libero import get_libero_path
        from libero.libero.envs.env_wrapper import ControlEnv

        suite = _suite()
        task = suite.get_task(task_id)
        bddl = os.path.join(get_libero_path("bddl_files"), task.problem_folder, task.bddl_file)
        self.task_id = task_id
        self.language = task.language
        self.render = render
        self.env_seed = env_seed
        self.env = ControlEnv(
            bddl_file_name=bddl,
            use_camera_obs=render,
            has_offscreen_renderer=render,
            camera_heights=cam_hw,
            camera_widths=cam_hw,
        )
        self.env.seed(env_seed)

    # ----- reset and stepping -------------------------------------------------
    def reset_to(self, flat_state: np.ndarray):
        """Hard reset, then restore a flattened MuJoCo state."""
        self.env.seed(self.env_seed)
        self.env.reset()
        return self.env.set_init_state(np.asarray(flat_state))

    def step(self, action):
        action = np.asarray(action, dtype=np.float64)
        if action.shape != (7,) or np.any(np.abs(action) > 1.0):
            raise ValueError("action must be 7-dim in [-1, 1]")
        return self.env.step(action)

    def close(self):
        self.env.env.close()

    # ----- ground truth -------------------------------------------------------
    @property
    def sim(self):
        return self.env.sim

    def flat_state(self) -> np.ndarray:
        return np.array(self.sim.get_state().flatten(), dtype=np.float64)

    def state_hash(self) -> str:
        return hashlib.sha256(self.flat_state().tobytes()).hexdigest()

    def success(self) -> bool:
        """Stock BDDL predicate. Not used for labels (LIBERO issue 157), only logged."""
        return bool(self.env.check_success())

    def eef_pos(self) -> np.ndarray:
        robot = self.env.robots[0]
        return np.array(self.sim.data.site_xpos[robot.eef_site_id])

    def gripper_qpos(self) -> np.ndarray:
        robot = self.env.robots[0]
        return np.array(self.sim.data.qpos[robot._ref_gripper_joint_pos_indexes])

    def object_names(self) -> List[str]:
        return list(self.env.env.obj_body_id.keys())

    def objects_of_interest(self) -> List[str]:
        return list(self.env.obj_of_interest)

    def object_pose(self, name: str):
        bid = self.env.env.obj_body_id[name]
        return np.array(self.sim.data.body_xpos[bid]), np.array(self.sim.data.body_xquat[bid])

    def all_object_poses(self) -> Dict[str, np.ndarray]:
        return {n: np.concatenate(self.object_pose(n)) for n in self.object_names()}

    def contacts(self, min_force: float = 0.0) -> List[dict]:
        """Active contacts with geom names, body names and normal force magnitude (N)."""
        import mujoco

        model, data = self.sim.model._model, self.sim.data._data
        out = []
        buf = np.zeros(6)
        for i in range(data.ncon):
            c = data.contact[i]
            mujoco.mj_contactForce(model, data, i, buf)
            f = float(abs(buf[0]))
            if f < min_force:
                continue
            g1, g2 = int(c.geom1), int(c.geom2)
            out.append(
                {
                    "geom1": mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_GEOM, g1),
                    "geom2": mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_GEOM, g2),
                    "body1": mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_BODY, int(model.geom_bodyid[g1])),
                    "body2": mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_BODY, int(model.geom_bodyid[g2])),
                    "normal_force": f,
                    "dist": float(c.dist),
                }
            )
        return out

    def gripper_geom_names(self) -> List[str]:
        g = self.env.robots[0].gripper
        return list(g.contact_geoms)


def rollout(sim: LiberoSim, flat_state: np.ndarray, actions: np.ndarray, record_states: bool = True):
    """Open-loop replay of `actions` from `flat_state`. Returns per-step flat states."""
    sim.reset_to(flat_state)
    states = [sim.flat_state()] if record_states else []
    for a in actions:
        sim.step(a)
        if record_states:
            states.append(sim.flat_state())
    return np.stack(states) if record_states else None
