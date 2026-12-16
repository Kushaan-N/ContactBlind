"""Exploratory (not confirmatory): sweep grasp offsets for the pick-and-place oracle.

Prints scene facts (object names, positions, end-effector start) and, for each grasp
offset, whether the object was lifted and where it ended relative to the goal object.
Output: results/phase1/oracle_dev/<job>_task<id>.json
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
import socket
import subprocess

import numpy as np

from src.envs.libero_env import LiberoSim, init_states
from src.policies.oracle import pick_place_phases, run_oracle


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", type=int, default=8)
    ap.add_argument("--obj", default="akita_black_bowl_1")
    ap.add_argument("--goal", default="plate_1")
    ap.add_argument("--radii", type=float, nargs="+", default=[0.0, 0.03, 0.045, 0.06, 0.075])
    ap.add_argument("--zs", type=float, nargs="+", default=[0.0, 0.02, 0.04])
    ap.add_argument("--init", type=int, default=0)
    args = ap.parse_args()

    sim = LiberoSim(args.task)
    s0 = init_states(args.task)[args.init]
    sim.reset_to(s0)
    print("language:", sim.language)
    print("objects:", sim.object_names())
    print("of interest:", sim.objects_of_interest())
    print("eef start:", np.round(sim.eef_pos(), 4), "gripper qpos:", np.round(sim.gripper_qpos(), 4))
    for n in sim.object_names():
        print("  ", n, np.round(sim.object_pose(n)[0], 4))
    bodies = sorted({c[k] for c in sim.contacts() for k in ("body1", "body2") if c[k]})
    print("bodies in contact at start:", bodies)

    rows = []
    dirs = {"+x": (1, 0), "-x": (-1, 0), "+y": (0, 1), "-y": (0, -1)}
    combos = [("c", (0, 0), 0.0)] + [(d, v, r) for (d, v), r in itertools.product(dirs.items(), args.radii) if r > 0]
    for (dname, vec, r), z in itertools.product(combos, args.zs):
        off = np.array([vec[0] * r, vec[1] * r, z])
        phases = pick_place_phases(args.obj, args.goal, off, place_offset=[0, 0, z + 0.03])
        actions, rec, bounds = run_oracle(sim, s0, phases, args.obj)
        tr = rec.trace(success=sim.success(), in_goal_final=sim.success())
        h = tr.obj_pos[:, 2] - tr.obj_pos[0, 2]
        lo, hi = bounds["lift"]
        goal_xy = sim.object_pose(args.goal)[0][:2]
        row = {
            "dir": dname, "r": r, "z": z, "n_steps": int(len(actions)),
            "lift_height_end_of_lift": float(h[hi - 1]),
            "max_height": float(h.max()),
            "finger_contact_frac_carry": float(tr.finger_contact[lo:bounds["lower"][1]].mean()),
            "final_dist_to_goal_xy": float(np.linalg.norm(tr.obj_pos[-1, :2] - goal_xy)),
            "final_height": float(h[-1]),
            "stock_success": bool(sim.success()),
        }
        rows.append(row)
        print(row, flush=True)
    out_dir = "results/phase1/oracle_dev"
    os.makedirs(out_dir, exist_ok=True)
    job = os.environ.get("SLURM_JOB_ID", "local")
    path = f"{out_dir}/{job}_task{args.task}.json"
    assert not os.path.exists(path)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    json.dump({"commit": commit, "host": socket.gethostname(), "args": vars(args), "rows": rows}, open(path, "w"), indent=1)
    print("wrote", path, "n_success", sum(r["stock_success"] for r in rows), "of", len(rows))


if __name__ == "__main__":
    main()
