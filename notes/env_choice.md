# Environment choice (Section 4.1)

Status: **proposed on 2026-12-16 from documentation only.** Every requirement below is
confirmed or refuted by a test in Phase 1. Evidence and links: `notes/availability.md`,
`notes/sources/availability_sim_policies.md`.

## Choice

Primary environment: **LIBERO, suite LIBERO-Goal** (robosuite 1.4.x on MuJoCo, pinned below 3.4).

Reasons:
1. It is the only LIBERO suite, and the only candidate environment, that covers all four required task types in one scene family, including the only push task.
2. About 20 released policy families cover it.
3. Released action-conditioned world models trained on it exist (RynnVLA-002, WorldVLA), and two evaluator papers (dWorldEval, CureWM) adapted Ctrl-World to it, so an E2 fine-tune is known to be feasible.
4. Object poses, contacts and segmentation are readable from the simulator.

Secondary environment: SimplerEnv Bridge, only if WorldGym is used as an evaluator. Verified: 4 tasks, all pick and place or stacking, no articulated or push task.

## Proposed tasks

| Role | LIBERO-Goal task (file index) | Language string |
|---|---|---|
| Pick and place | 8 | put the bowl on the plate |
| Push | 5 | push the plate to the front of the stove |
| Articulated | 0 | open the middle drawer of the cabinet |
| Stable grasp during transport | 2 | put the wine bottle on top of the cabinet |
| Reserve (knob) | 7 | turn on the stove |

The pilot task is task 8 (pick and place), because all four CD construction methods apply to it.

## Requirement checklist

| Requirement (Section 4.1) | Status |
|---|---|
| Object poses, contact pairs, contact forces readable every step | Poses and contact pairs: documented. Forces: needs direct `mujoco.mj_contactForce`, to be tested |
| Bit-exact deterministic reset and replay from a seed | **Met on Intel nodes, tested 2026-12-16** (`scripts/check_determinism.py`, results in `results/phase1/determinism/`). Replaying the same actions from the same restored state is bit-identical in 12 of 12 cases (4 tasks, 3 init states, 160 steps with contact), after a hard reset and in a fresh environment, on every node tested. With one fixed action file, two Intel CPU types (Xeon Gold 5220 on two nodes, Xeon Platinum 8352Y) give identical states. AMD EPYC 7543 gives different states in 12 of 12 cases. **Rule: all ground truth and all pair replays run on Intel nodes (`--constraint=intel`), and every result file records the CPU model.** GPU nodes are not yet tested |
| At least 4 tasks covering the four types | Met on paper (table above) |
| Evaluator's camera view and resolution can be rendered | agentview and wrist at any resolution. Ctrl-World wants 3 views (1 wrist, 2 third-person): a second third-person camera must be added to the scene for an E2 built on it |
| Known controller type | OSC_POSE, delta end-effector pose, 7-dim in [-1, 1], 20 Hz, 0.05 m and 0.5 rad per unit, gripper last. Perturbation wrappers act in this space |

## Consequences for the pair design

- A grasp offset of 1.0 cm (the proposed T_cd_mean) is 0.2 action units for one step, so the sweep range in Section 5.2 is well inside the controller's resolution.
- Success and failure labels are computed by this project's own predicates on simulator state, not by the stock BDDL predicates, which ignore contact and latch on the first true frame (LIBERO issue 157).
- All ground truth is generated on one pinned software stack and, if the determinism test shows CPU dependence, on one node type.
