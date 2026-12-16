"""Phase 1 determinism check (spec Section 4.1): replay the same actions, assert identical states.

For each task and init state: a scripted reach, close and lift toward the first object of
interest produces an action sequence with contact. The sequence is then replayed (a) in the
same env after a hard reset and (b) in a fresh env instance. All per-step flattened MuJoCo
states must be bit-identical. Per-run state hashes are written so runs on different node
types can be compared afterwards.

Output: results/phase1/determinism/<job>_<host>.json (one new file per run).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import socket
import subprocess
import time

import numpy as np

from src.envs.libero_env import LiberoSim, init_states, rollout


def scripted_actions(sim, flat_state, n_noise_seed=0):
    """Closed-loop P-controller once, to obtain a fixed action sequence that makes contact."""
    rng = np.random.default_rng(n_noise_seed)
    sim.reset_to(flat_state)
    # Objects of interest can be regions (for example a drawer region). Use the first one
    # that is a tracked body, else the first tracked body in the scene.
    tracked = sim.object_names()
    name = next((n for n in sim.objects_of_interest() if n in tracked), tracked[0])
    actions = []
    phases = [("above", 60, -1.0), ("down", 40, -1.0), ("close", 20, 1.0), ("lift", 40, 1.0)]
    for phase, n, grip in phases:
        for _ in range(n):
            obj, _ = sim.object_pose(name)
            eef = sim.eef_pos()
            if phase == "above":
                target = obj + np.array([0.0, 0.0, 0.10])
            elif phase == "down":
                target = obj + np.array([0.0, 0.0, 0.01])
            elif phase == "close":
                target = eef
            else:
                target = eef + np.array([0.0, 0.0, 0.05])
            a = np.zeros(7)
            a[:3] = np.clip((target - eef) / 0.05 * 0.5, -1, 1)
            a[:3] += rng.normal(0, 0.02, 3)
            a = np.clip(a, -1, 1)
            a[6] = grip
            sim.step(a)
            actions.append(a)
    return np.stack(actions)


def cpu_model():
    try:
        for line in open("/proc/cpuinfo"):
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", type=int, nargs="+", default=[8, 5, 0, 2])
    ap.add_argument("--n-init", type=int, default=3)
    ap.add_argument("--out-dir", default="results/phase1/determinism")
    ap.add_argument("--save-actions", default=None, help="write the generated action sequences to this npz")
    ap.add_argument("--load-actions", default=None, help="replay action sequences from this npz instead of generating")
    args = ap.parse_args()
    config = {"tasks": args.tasks, "n_init": args.n_init, "script": "scripts/check_determinism.py",
              "load_actions": args.load_actions}
    loaded = dict(np.load(args.load_actions)) if args.load_actions else None
    saved = {}
    config_hash = hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()[:12]
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    import mujoco
    import robosuite

    t0 = time.time()
    rows, all_ok = [], True
    for task in args.tasks:
        inits = init_states(task)
        sim = LiberoSim(task)
        for k in range(args.n_init):
            s0 = inits[k]
            key = f"t{task}_i{k}"
            if loaded is not None:
                actions = loaded[key]
            else:
                actions = scripted_actions(sim, s0, n_noise_seed=1000 * task + k)
            saved[key] = actions
            a = rollout(sim, s0, actions)
            b = rollout(sim, s0, actions)
            fresh = LiberoSim(task)
            c = rollout(fresh, s0, actions)
            n_contacts = len(fresh.contacts())
            tracked = fresh.object_names()
            obj = next((n for n in fresh.objects_of_interest() if n in tracked), tracked[0])
            lifted = float(fresh.object_pose(obj)[0][2])
            fresh.close()
            same_env = bool(np.array_equal(a, b))
            fresh_env = bool(np.array_equal(a, c))
            reset_exact = bool(np.array_equal(a[0], np.asarray(s0, dtype=np.float64)))
            all_ok &= same_env and fresh_env
            rows.append(
                {
                    "task": task,
                    "init": k,
                    "n_steps": int(len(actions)),
                    "same_env_identical": same_env,
                    "fresh_env_identical": fresh_env,
                    "max_abs_diff_same_env": float(np.max(np.abs(a - b))),
                    "max_abs_diff_fresh_env": float(np.max(np.abs(a - c))),
                    "restored_state_equals_saved": reset_exact,
                    "actions_sha256": hashlib.sha256(actions.tobytes()).hexdigest(),
                    "final_state_sha256": hashlib.sha256(a[-1].tobytes()).hexdigest(),
                    "all_states_sha256": hashlib.sha256(a.tobytes()).hexdigest(),
                    "final_object_z": lifted,
                    "final_n_contacts": n_contacts,
                }
            )
            print(rows[-1], flush=True)
        sim.close()
    out = {
        "commit": commit,
        "config": config,
        "config_hash": config_hash,
        "host": socket.gethostname(),
        "cpu": cpu_model(),
        "mujoco": mujoco.__version__,
        "robosuite": robosuite.__version__,
        "numpy": np.__version__,
        "all_identical": bool(all_ok),
        "wall_time_s": round(time.time() - t0, 1),
        "rows": rows,
    }
    os.makedirs(args.out_dir, exist_ok=True)
    if args.save_actions:
        assert not os.path.exists(args.save_actions), f"refusing to overwrite {args.save_actions}"
        np.savez(args.save_actions, **saved)
    job = os.environ.get("SLURM_JOB_ID", "local")
    path = os.path.join(args.out_dir, f"{job}_{out['host']}.json")
    assert not os.path.exists(path), f"refusing to overwrite {path}"
    with open(path, "w") as f:
        json.dump(out, f, indent=1)
    print("wrote", path, "all_identical =", all_ok)
    raise SystemExit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
